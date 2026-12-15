"""Fixture-specific checks. This module does not interpret prose."""

from dataclasses import dataclass
import json
from pathlib import Path
import re


class InputError(ValueError):
    """An input could not be loaded or does not follow the file contract."""


Span = tuple[str, int, int]
Scalar = str | int | bool


@dataclass(frozen=True)
class ClaimRule:
    value: Scalar
    groups: tuple[frozenset[Span], ...]


@dataclass(frozen=True)
class Lesson:
    directory: Path
    id: str
    title: str
    sources: dict[str, list[str]]
    fields: dict[str, str]
    claims: dict[str, ClaimRule]
    unknowns: dict[str, str]


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise InputError(f"{path.name}: {error}") from error


def read_json(path: Path) -> object:
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise InputError(f"duplicate JSON key {key!r}")
            result[key] = value
        return result

    def invalid_constant(value):
        raise InputError(f"{value} is not a JSON value")

    try:
        return json.loads(
            read_text(path), object_pairs_hook=unique_object, parse_constant=invalid_constant
        )
    except (ValueError, RecursionError) as error:
        raise InputError(f"{path.name}: {error}") from error


def _object(value, at: str, keys: set[str] | None = None) -> dict:
    if not isinstance(value, dict):
        raise InputError(f"{at} must be an object")
    if keys is not None and set(value) != keys:
        missing = sorted(keys - value.keys())
        extra = sorted(value.keys() - keys)
        raise InputError(f"{at}: wrong keys (missing {missing}, unexpected {extra})")
    return value


def _array(value, at: str) -> list:
    if not isinstance(value, list):
        raise InputError(f"{at} must be an array")
    return value


def _text(value, at: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise InputError(f"{at} must be a nonempty string")
    return value


def _text_map(value, at: str) -> dict[str, str]:
    return {
        _text(key, f"{at} key"): _text(item, f"{at}.{key}")
        for key, item in _object(value, at).items()
    }


def _scalar(value, at: str) -> Scalar:
    if type(value) not in (str, int, bool) or isinstance(value, str) and not value.strip():
        raise InputError(f"{at} must be a nonempty string, integer, or boolean")
    return value


def _line(value, at: str) -> int:
    if type(value) is not int:
        raise InputError(f"{at} must be an integer line number")
    return value


def _version(value, at: str):
    if type(value) is not int or value != 1:
        raise InputError(f"{at}.schema_version must be 1")


def _slice(sources: dict[str, list[str]], span: Span) -> str:
    source, start, end = span
    if source not in sources:
        raise KeyError(source)
    lines = sources[source]
    if not 1 <= start <= end <= len(lines):
        raise IndexError(f"use inclusive lines within 1–{len(lines)}")
    return "\n".join(lines[start - 1:end])


def load_lesson(directory: Path) -> Lesson:
    path = directory / "rubric.json"
    at = f"{directory.name}/rubric.json"
    keys = {"schema_version", "id", "title", "sources", "fields", "claims", "unknowns"}
    data = _object(read_json(path), at, keys)
    _version(data["schema_version"], at)
    lesson_id = _text(data["id"], f"{at}.id")
    if lesson_id == "all" or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", lesson_id):
        raise InputError(f"{at}.id must be a lowercase slug other than 'all'")

    sources = {}
    source_paths = _text_map(data["sources"], f"{at}.sources")
    source_root = (directory / "sources").resolve()
    if not source_root.is_relative_to(directory.resolve()):
        raise InputError(f"{at}: sources directory must stay within the lesson")
    for source, name in source_paths.items():
        relative = Path(name)
        candidate = (directory / relative).resolve()
        if relative.is_absolute() or not candidate.is_relative_to(source_root):
            raise InputError(f"{at}: source {source!r} must stay inside sources/")
        lines = read_text(candidate).splitlines()
        if not lines:
            raise InputError(f"{at}: source {source!r} is empty")
        sources[source] = lines

    rules = {}
    for claim_id, raw in _object(data["claims"], f"{at}.claims").items():
        _text(claim_id, f"{at}.claims key")
        location = f"{at}.claims.{claim_id}"
        rule = _object(raw, location, {"value", "support_any"})
        groups = []
        for group in _array(rule["support_any"], f"{location}.support_any"):
            spans = []
            for row in _array(group, f"{location} support group"):
                parts = _array(row, f"{location} source span")
                if len(parts) != 3:
                    raise InputError(f"{location}: source spans use [source, start, end]")
                source = _text(parts[0], location)
                span = (source, _line(parts[1], location), _line(parts[2], location))
                try:
                    _slice(sources, span)
                except (KeyError, IndexError) as error:
                    raise InputError(f"{location}: invalid source span {span!r}") from error
                spans.append(span)
            if not spans or len(set(spans)) != len(spans):
                raise InputError(f"{location}: each group needs distinct source spans")
            groups.append(frozenset(spans))
        if not groups:
            raise InputError(f"{location}: configure at least one source group")
        rules[claim_id] = ClaimRule(_scalar(rule["value"], location), tuple(groups))
    if not rules:
        raise InputError(f"{at}: configure at least one expected claim")
    unknowns = _text_map(data["unknowns"], f"{at}.unknowns")
    if rules.keys() & unknowns.keys():
        raise InputError(f"{at}: an ID cannot be both known and unknown")
    return Lesson(
        directory, lesson_id, _text(data["title"], f"{at}.title"), sources,
        _text_map(data["fields"], f"{at}.fields"), rules, unknowns,
    )


def grade(lesson: Lesson, response: object) -> dict:
    """Return an auditable report, or raise InputError on malformed input."""
    keys = {"schema_version", "lesson", "fields", "claims", "unknowns"}
    response = _object(response, "response", keys)
    _version(response["schema_version"], "response")
    if _text(response["lesson"], "response.lesson") != lesson.id:
        raise InputError(f"response.lesson must be {lesson.id!r} for this rubric")
    fields = _text_map(response["fields"], "response.fields")
    unknowns = _text_map(response["unknowns"], "response.unknowns")
    issues = []
    supported = []

    def report(code: str, at: str, message: str):
        issues.append({"code": code, "location": at, "message": message})

    def compare_map(given: dict, expected: dict, section: str, stem: str):
        for key, value in expected.items():
            if key not in given:
                report(f"missing_{stem}", f"{section}.{key}", f"Expected {value!r}")
            elif given[key] != value:
                report(f"{stem}_value", f"{section}.{key}", f"Expected {value!r}, got {given[key]!r}")
        for key in sorted(given.keys() - expected.keys()):
            report(f"unexpected_{stem}", f"{section}.{key}", "Not in the lesson rubric")

    compare_map(fields, lesson.fields, "fields", "field")
    compare_map(unknowns, lesson.unknowns, "unknowns", "unknown")
    seen = set()
    for i, raw in enumerate(_array(response["claims"], "response.claims")):
        at = f"claims[{i}]"
        claim = _object(raw, at, {"id", "value", "evidence"})
        claim_id = _text(claim["id"], f"{at}.id")
        if claim_id in seen:
            raise InputError(f"{at}: duplicate claim id {claim_id!r}")
        seen.add(claim_id)
        value = _scalar(claim["value"], f"{at}.value")
        rule = lesson.claims.get(claim_id)
        start_issue_count = len(issues)
        if rule is None:
            report("unexpected_claim", at, f"No fixture fact named {claim_id!r}")
        elif type(value) is not type(rule.value) or value != rule.value:
            report("claim_value", at, f"{claim_id}: expected {rule.value!r}, got {value!r}")
        if claim_id in unknowns:
            report("conflicting_status", at, f"{claim_id!r} is both claimed and marked unknown")

        approved = frozenset().union(*rule.groups) if rule else frozenset()
        valid = set()
        span_ids = set()
        for j, raw_evidence in enumerate(_array(claim["evidence"], f"{at}.evidence")):
            loc = f"{at}.evidence[{j}]"
            entry = _object(raw_evidence, loc, {"source", "start", "end", "quote"})
            source = _text(entry["source"], f"{loc}.source")
            start = _line(entry["start"], f"{loc}.start")
            end = _line(entry["end"], f"{loc}.end")
            quote = _text(entry["quote"], f"{loc}.quote")
            span = (source, start, end)
            if span in span_ids:
                report("duplicate_evidence", loc, f"Repeated source span {span!r}")
                continue
            span_ids.add(span)
            try:
                actual = _slice(lesson.sources, span)
            except KeyError:
                report("unknown_source", loc, f"{source!r} is not in the source packet")
            except IndexError as error:
                report("line_range", loc, f"{source}: {error}")
            else:
                if quote.replace("\r\n", "\n").replace("\r", "\n") != actual:
                    report("quote_mismatch", loc, "Quote must match the cited lines exactly")
                elif rule and span not in approved:
                    report("evidence_not_allowed", loc, f"{span!r} does not support {claim_id!r} in this rubric")
                else:
                    valid.add(span)

        if rule:
            if not any(group <= valid for group in rule.groups):
                report("incomplete_support", at, f"{claim_id}: no complete allowed source group")
            if len(issues) == start_issue_count:
                supported.append(claim_id)

    for claim_id in lesson.claims.keys() - seen:
        report("missing_claim", f"claims.{claim_id}", "Expected a claim with evidence")

    # Stable sort makes output reproducible across Python hash seeds.
    issues.sort(key=lambda item: (item["location"], item["code"]))
    covered = len(supported)
    required = len(lesson.claims)
    return {
        "lesson": lesson.id,
        "passed": not issues,
        "evidence_coverage": {
            "supported": covered, "required": required, "percent": round(100 * covered / required, 1)
        },
        "supported_claims": [claim_id for claim_id in lesson.claims if claim_id in supported],
        "issues": issues,
    }

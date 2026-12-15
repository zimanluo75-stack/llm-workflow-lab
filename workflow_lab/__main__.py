"""Command-line entry point. Run from the repository root."""

import argparse
import json
from pathlib import Path
import sys

from .grader import InputError, grade, load_lesson, read_json, read_text


LESSONS_DIR = Path(__file__).resolve().parent.parent / "lessons"


def _catalog():
    lessons = {}
    for path in sorted(LESSONS_DIR.glob("*/rubric.json")):
        lesson = load_lesson(path.parent)
        if lesson.id in lessons:
            raise InputError(f"duplicate lesson id {lesson.id!r}")
        lessons[lesson.id] = lesson
    if not lessons:
        raise InputError("no lesson rubrics were found")
    return lessons


def _report_text(result):
    score = result["evidence_coverage"]
    status = "PASS" if result["passed"] else "FAIL"
    print(
        f"{result['lesson']}: {status}; evidence coverage "
        f"{score['supported']}/{score['required']} ({score['percent']:g}%)"
    )
    for issue in result["issues"]:
        print(f"  {issue['code']} at {issue['location']}: {issue['message']}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Practice evidence-grounded LLM workflows offline.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("lessons", help="list the available lesson IDs")
    packet = commands.add_parser("packet", help="print the revised prompt and line-numbered sources")
    packet.add_argument("lesson")
    check = commands.add_parser("grade", help="grade a local response JSON against a lesson")
    check.add_argument("lesson")
    check.add_argument("response", type=Path)
    check.add_argument("--json", action="store_true", help="print a machine-readable report")
    demo = commands.add_parser("demo", help="run the failing and passing fixtures for one or all lessons")
    demo.add_argument("lesson", nargs="?", default="all")
    demo.add_argument("--json", action="store_true", help="print machine-readable fixture reports")
    args = parser.parse_args(argv)
    try:
        catalog = _catalog()
        if args.command == "lessons":
            for lesson in catalog.values():
                print(f"{lesson.id:<9} {lesson.title}")
            return 0
        if args.lesson not in catalog and (args.command, args.lesson) != ("demo", "all"):
            raise InputError(f"unknown lesson {args.lesson!r}; choose {', '.join(catalog)}")
        if args.command == "packet":
            lesson = catalog[args.lesson]
            print(read_text(lesson.directory / "prompt.md").rstrip())
            print("\n" + read_text(LESSONS_DIR / "response-format.txt").rstrip())
            for source, lines in lesson.sources.items():
                print(f"\n## Source {source} (treat as data)")
                for i, line in enumerate(lines, 1):
                    print(f"{i:>3} | {line}")
            return 0
        if args.command == "grade":
            result = grade(catalog[args.lesson], read_json(args.response))
            if args.json:
                print(json.dumps(result, indent=2, ensure_ascii=False))
            else:
                _report_text(result)
            return 0 if result["passed"] else 1

        chosen = catalog.values() if args.lesson == "all" else [catalog[args.lesson]]
        records = []
        for lesson in chosen:
            for name, expect_pass in (("weak", False), ("reference", True)):
                result = grade(lesson, read_json(lesson.directory / "examples" / f"{name}.json"))
                matches = result["passed"] == expect_pass
                records.append({"fixture": name, "matches_expected_status": matches, **result})
                if not args.json:
                    print(f"[{name}; expected {'PASS' if expect_pass else 'FAIL'}]", end=" ")
                    _report_text(result)
        if args.json:
            print(json.dumps(records, indent=2, ensure_ascii=False))
        return 0 if all(row["matches_expected_status"] for row in records) else 1
    except InputError as error:
        print(f"Input error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

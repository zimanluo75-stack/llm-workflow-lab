# LLM Workflow Lab

Practice turning a small source packet into an answer another person can
verify. Three hands-on lessons cover prompt rewriting, research handoffs, and
version-aware fact checking. Run every exercise offline in Python with
synthetic data. No account, API key, model client, or install step is needed.

[简体中文快速开始](README.zh-CN.md) · [Maintainer roadmap](MAINTAINING.md)

## Quick start

Use Python 3.10+ from the project folder. On Windows, use `py -3` if `python`
is not on your PATH; on macOS/Linux, `python3` may be the command name.

~~~shell
python -m workflow_lab lessons
python -m workflow_lab demo
python -m unittest discover -s tests -v
~~~

The demo runs a deliberately weak and a reference response per lesson. Seeing
three weak responses fail is expected; the demo exits successfully when all six
results match their expected status. The responses are hand-written fixtures,
not measured results from any model.

| Lesson | What you will revise | Expected before → after |
| --- | --- | --- |
| [Rewrite](lessons/01-rewrite/README.md) | Replace a causal question with a bounded evidence task. | 1/3 → 3/3 |
| [Handoff](lessons/02-handoff/README.md) | Preserve a checked run's version, decision and next check. | 2/5 → 5/5 |
| [Audit](lessons/03-audit/README.md) | Separate a draft from a released source; cite both sides of a comparison. | 2/4 → 4/4 |

### Run an exercise on your own answer

~~~shell
python -m workflow_lab packet audit
python -m workflow_lab grade audit lessons/03-audit/examples/reference.json --json
~~~

Read the packet in your terminal and write a response JSON, or copy only this
synthetic packet to a model you choose. Save your attempt (for example,
`work/my-audit.json`) and grade it with
`python -m workflow_lab grade audit work/my-audit.json`. Use the issue codes and
citations to revise the answer. The local program never calls a model or sends
files anywhere.

| Command exit status | Meaning |
| --- | --- |
| 0 | Grade passed, demo expectations matched, or packet/list printed. |
| 1 | Well-formed response did not pass, or a demo expectation did not match. |
| 2 | Command usage, wrong lesson, malformed JSON/schema, or local input error. |

## What the checker measures

- **Rules:** response shape, exact lesson fields, expected fact and unknown IDs,
  canonical values and value types, and explicitly recorded unknowns.
- **Evidence:** every citation names a packet source, gives an inclusive one-based
  line range, and quotes those full lines verbatim. A fact must match at least
  one approved complete group of source spans. Some groups require two sources.
- **Coverage:** correctly valued claims with complete evidence and no
  claim-level issues ÷ expected claims. Extra claims, invalid evidence, and
  missing required fields or unknowns prevent a pass even at 100% coverage.
  An unparseable record has no grade.

This checker is an answer key for a fixed workbook. It cannot judge prose
quality, validate the provenance of real sources, detect general hallucinations,
or prove that a rubric is correct. For new material, establish the authority and
date of the sources first, then review whether each quoted passage really
supports the claim.

## Project map

- `lessons/`: three guides with revised prompts, source packets, rubrics, and
  both weak and reference responses.
- `workflow_lab/`: the CLI, input validation and checks.
- `tests/`: built-in `unittest` regressions for passing cases, failure cases,
  and CLI behavior.
- [Maintainer roadmap](MAINTAINING.md): add a lesson and prepare a release.

Release status: initial review version. A license has not been selected.

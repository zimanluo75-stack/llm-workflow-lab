# Maintaining the lab

Keep the tutorial runnable offline with Python's standard library. Prefer
small synthetic packets with one clear lesson over large lists of prompts.

## Add one lesson

1. Create a new numbered directory under `lessons/`. Copy the structure of
   one existing lesson, not its scenario. Give the rubric a unique lowercase
   lesson ID and a short title.
2. Put fictional UTF-8 source text in `sources/`. Each exact line becomes
   part of the exercise. Keep an older version or contradictory note only if
   the exercise teaches how to handle it.
3. Write the before prompt and guided exercise in the lesson's `README.md`.
   Write `prompt.md` for a fresh reader. Specify fact IDs, controlled field
   values, the expected output shape, and when to mark an item unknown.
4. Create `rubric.json` with `schema_version: 1`, `id`, `title`, `sources`
   (short IDs to files under `sources/`), exact `fields`, `claims`, and
   `unknowns` (IDs to reason codes). Each claim rule contains a canonical
   `value` and `support_any`.
5. Add one grounded response and one instructive failure in `examples/`.
   The lesson is discovered automatically; extend the inventory and exact
   coverage expectations in the tests, and add links to both READMEs.

A `support_any` entry is a list of alternative evidence groups. Each group
contains one or more `[source, start, end]` spans; a response needs all spans
in at least one group. For example:

~~~json
{
  "value": true,
  "support_any": [
    [["DRAFT", 2, 2], ["RELEASE", 3, 3]],
    [["SUMMARY", 5, 7]]
  ]
}
~~~

This accepts both designated alternative support paths, provided quotes match
the actual packet. Extra spans that aren't allowed for that claim are rejected.
If you edit a source file, review every affected line range and quotation.
Treat sentence meaning and source authority as manual review questions.

## Before each release

- Run `python -m workflow_lab demo` and
  `python -m unittest discover -s tests -v`.
- Read each changed packet without looking at the answer. Confirm that a new
  learner can reach the reference, and that the negative example fails for
  the stated reason.
- Check that all examples are fictional and shareable. Keep personal notes,
  external credentials, and copyrighted inputs out of fixtures and archives.
- Record test outcomes and credit actual contributors. Do not add placeholder
  authors, made-up run counts, or fabricated before/after model measurements.
- Before a public release, decide on a license and publication destination.
  The current draft has no license and does not grant a public reuse license.
  Major changes to response or rubric shape need a new schema version with a
  short migration note.

## Suggested next milestones

1. **Workshop trial:** ask a new reader to complete one lesson independently.
   Record where they confuse excerpt authenticity with support for the claim.
2. **Rubric refinement:** add deliberate cases for units, dates, and changed
   source versions. For each case write reference and weak fixtures before
   changing the checker.
3. **Release automation:** once a public repository is approved, run the offline
   tests in CI across Python versions and operating systems with no secrets.
   Keep model comparisons optional, separately sourced, and reproducible.

# Handoff: pass a checked OCR run to a new reader

Prepare the factual handoff for someone who has no access to prior conversation.
They need to reproduce what was checked and know the next action.

- Set lesson to "handoff". Use fields task="continue_checked_run" and
  scope="R04_only".
- Record dataset_version exactly as written, reference_count and exact_matches
  as integers, and baseline_decision as "keep_R04" if that is what the memo says.
- Express the prescribed next action as next_check="run_rotated_label_holdout"
  if it appears in the decision memo.
- If there is no holdout result, record holdout_outcome="not_recorded" in unknowns;
  this means no result is recorded in this exercise, not that a run definitely
  never occurred anywhere. Do not promote or invent another run.
- Cite a direct line for each completed check, decision, and prescribed action.

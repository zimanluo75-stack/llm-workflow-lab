# Lesson 2: Hand off a checked run (10 minutes)

**Before prompt:** “Summarize the OCR work so the next person can take over.”

A fresh reader needs a reproducible state. Here that means a dataset version,
the exact numerator and denominator, the decision already made, and the next
unverified check. A pending test does not become a failed test in the handoff.

1. Run the weak and reference examples.
2. Read the two separate sources. Draft the handoff with the revised prompt.
3. Have a fresh reader (or yourself without the earlier notes) name the baseline
   and next step using only your response and its cited evidence.

~~~shell
python -m workflow_lab demo handoff
python -m workflow_lab packet handoff
python -m workflow_lab grade handoff lessons/02-handoff/examples/reference.json
~~~

**Expected:** the weak example scores **2/5**, and the reference scores **5/5**.
The weak example conflates the 9 matches with the total sample of 12, drops the
dataset version, reverses the baseline decision, and falsely labels the next
check as failed. Fix each reported issue against the logs.

**Transfer exercise:** Add an invented later run to a separate, unpublished
packet. Ask which decision and run ID would actually need updating, rather than
blindly replacing every mention of the earlier run.

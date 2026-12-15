# Lesson 3: Verify a draft against the released version (10 minutes)

**Before prompt:** “Look through the bulletin and tell me the allowance and
whether weekends count.”

An exact quote can still support the wrong version of a claim. Read the source
authority before the figures. A comparison must cite both sides; a margin note
cannot settle applicability for a released policy.

1. Run the weak and reference examples.
2. Print the packet, then trace the four factual entries and the unresolved
   weekend question. Correct the weak answer. Quote the line text, not its
   printed number.
3. As a controlled test, keep the quote from the old version for the current
   allowance. Grade the response to see why exact matching alone is insufficient.

~~~shell
python -m workflow_lab demo audit
python -m workflow_lab packet audit
python -m workflow_lab grade audit lessons/03-audit/examples/reference.json
~~~

**Expected:** the weak example scores **2/4**, and the reference scores **4/4**.
The weak answer uses the draft allowance, cites only the release for a two-way
comparison, and turns a guess into a stated rule. A human should still check
that the rubric's choice of the authoritative source is justified.

**Transfer exercise:** Change just the claimed current allowance to the old
number, leaving the correct v2 citation. The quote still matches, but the
claim value should fail.

# Lesson 1: Rewrite the request (8 minutes)

**Before prompt:** “Tell me whether the timer saves time.”

This wording asks for a causal answer the synthetic one-group log cannot supply.
Rewrite it into a task that states the audience, permitted sources, output
format, and what to do with an unanswered question.

1. Run the lesson below to compare the provided weak answer with the reference.
2. Print the revised prompt with its source packet. Write your own JSON answer
   from the sources, or optionally try the packet in a model you choose.
3. Grade your answer. Find the actual cited line before changing an answer just
   to raise the score.

~~~shell
python -m workflow_lab demo rewrite
python -m workflow_lab packet rewrite
python -m workflow_lab grade rewrite lessons/01-rewrite/examples/reference.json
~~~

**Expected:** the weak example scores **1/3**, and the reference scores **3/3**.
The weak example's session count is numerically correct but its quote does not
establish it. Correct the evidence by reading the log. The proposed positive
timer effect should instead remain unknown.

**Transfer exercise:** Rewrite another vague summary prompt using an invented
three-line log. Name one observation it can support and one inference it cannot.

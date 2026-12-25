# Review automated tests

Use `qa-review-tests`.

Review [diff or test paths] against [contract]. Trace checks into helpers. Look for false
passes, missing registrations, shared state and cleanup failures. Rank findings by impact.
Give file and line, trigger, consequence and smallest correction. Distinguish reproduced
failures from risks. State any unverified areas and leave files unchanged.

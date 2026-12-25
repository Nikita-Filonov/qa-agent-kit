# Isolate a dependency

Use `python-write-isolated-tests`.

Exercise [public operation] with [dependency] controlled at [boundary]. Keep the decision
under test real. Compare a success with [failure or invalid input]. Check the public outcome
and recorded interactions, including any forbidden call. Run both cases and identify what
the double leaves unverified.

# Choose scenarios by the defects they distinguish

Write two plausible implementations that produce the same response to a happy-path request.
Design the smallest observation that separates them.

## Example — rejected updates

A correct service rejects an empty name before persistence. A defective service assigns the
empty name, saves the profile, then returns the same 422. Both pass an error-body check. The
[Users scenario][rename-test] reads the
original identity after the rejection.

| Variant                   | Why include it?                              | What would make it inconclusive?               |
| ------------------------- | -------------------------------------------- | ---------------------------------------------- |
| New nonempty first name   | Detects an endpoint that ignores all changes | New name equals old name                       |
| Explicit empty first name | Exercises the lower bound                    | Serializer omits the field                     |
| Omitted first name        | Tests preservation if PATCH supports it      | No other field changes and no independent read |
| Overlong name             | Distinguishes upper-bound validation         | Another invalid field fails first              |

The Users suite covers the first two rows. Before adding the others, check whether the
endpoint accepts partial updates and what length limit it enforces.

## Pick a control that can falsify your explanation

A successful owner read followed by a failed visitor read tells you little if both the token
and target changed. Keep the resource ID constant. Establish the owner can see it, supply a
second authenticated actor and compare the documented refusal. If the API intentionally hides
existence behind 404, a misspelled route can produce the same response. Retain the actual
request path and a positive control on that operation.

For a rule such as “stock cannot go below zero,” choose inputs on both sides of the boundary.
A service that rejects every order passes all negative rows. The last available unit must
result in a successful reservation and a readable zero balance. An
[already empty shelf][add-scenario] tests the other side.

## Reduce the matrix

Hold unrelated inputs valid. Vary one boundary at a time until two decisions interact. For a
stock decision, exact availability and one unit short distinguish different comparison
operators. Crossing every stock row with every transport failure rarely adds evidence.

For each retained case identify the trigger, expected result, false pass it excludes,
isolation need and observation deadline. If only the data changes,
[parameterize][parametrization]. If the preparation or evidence
changes, separate the scenarios.

[rename-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/rename_test.go
[add-scenario]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/base/quality/add-scenario.md
[parametrization]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/pytest/parametrization.md

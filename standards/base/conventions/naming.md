---
rules:
  - Name each case for the action and its observable consequence.
---

# Name the action and its observable consequence

A useful failure name tells the reader which guarantee was lost. “Test update user error”
covers malformed input, insufficient permissions and storage failure.
[“An empty first name leaves the profile unchanged”][rename-test]
identifies both the trigger and the consequence.

## Choose names at the call site

| Meaning             | Example                                         | What the reader can infer                     |
| ------------------- | ----------------------------------------------- | --------------------------------------------- |
| Request data        | `CreateUserRequest`                             | Supplied by the caller                        |
| Persisted record    | `User`                                          | May contain server-assigned fields            |
| Distinct roles      | `target` and `remaining`                        | Reordering inputs cannot change their meaning |
| Immediate operation | `get_reservation`                               | One attempt with an observable response       |
| Bounded observation | `wait_for_reservation`                          | May repeat reads and time out                 |
| Domain check        | `verify_unchanged` on a reservation expectation | Requires an earlier snapshot                  |

Keep the domain in the nearest stable context. In a warehouse package, a short name can be
precise. In a mixed report, include the operation, outcome and variant. Runner metadata can
supply the domain once.

## Avoid accidental promises

A helper called `get_user` that creates a user on 404 changes the scenario. Give preparation
its own name and leave absence observable. Likewise, reserve “confirmed” for a final decision.
A receipt may only mean accepted.

Check [Python naming][naming] and
[Go naming][conventions-naming] for language-specific choices. To review, read two
failed case names without their source. If they differ only by a random ID, give the variants
stable names and move that ID into the failure evidence.

[rename-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/rename_test.go
[naming]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/conventions/naming.md
[conventions-naming]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/conventions/naming.md

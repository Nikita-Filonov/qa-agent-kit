# How do you obtain two independent actors?

Two requests for the same account fixture normally return one account. A permission check can
accidentally become a self-read when both “owner” and “visitor” refer to that cached value.
Establish identity before issuing the tested call.

## Choose by cardinality

| Requirement                                       | Design                                                        |
| ------------------------------------------------- | ------------------------------------------------------------- |
| One registered user reached through HTTP and gRPC | Reuse the same [account][accounts]                            |
| Exactly two stable roles                          | Give each role an independent creation path and credential    |
| One role with a case-selected property            | Pass a typed variant into setup                               |
| An arbitrary number of records within an attempt  | Supply a factory with explicit creation and cleanup ownership |

A toolset accessor returning the same cached value under another name does not create a second
actor. A builder producing two different emails has created only inputs. The
[registration mapping][users] can be reused
while each network creation needs independent tracking.

## Select a variant or create another actor

Use a
[parameterized fixture](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/fixture#parameterised-fixtures)
for a runner default and a case override. Register `Default(params)` on the runner and
`For(params)` on the case. A single accessor reads the selected variant. This fits one account
whose initial state depends on the test. Selecting a different variant in a sibling case gives
that case its own attempt.

For a sender and a recipient needed simultaneously, a factory can instead produce two fixture
definitions with different names and a common constructor implementation. Make the downstream
credential depend on the corresponding account. Two account keys plus one shared token fixture
can still turn both HTTP clients into the same actor.

For a batch whose size is only known at runtime, resolve a factory once and let each call
acquire its own record. Return a domain value with the identity needed for follow-up actions.
Keep acquired handles in attempt-local state so later cleanup can release just those records.

## Keep partial creation recoverable

For a batch factory, retain every successfully acquired handle before moving to the next item.
Release in dependency order. If the second creation fails, the first still needs its owner.
Avoid assuming that a cached factory also caches its products.

For two actors, assert that their IDs differ, prove the owner can read the selected target,
then change only the credential. A rejection against an unknown target would otherwise look
like correct access control. Inspect [fixture semantics][fixtures] before adding shared
state.

[accounts]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/fixtures/accounts.go
[users]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/builders/users.go
[fixtures]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/fixtures.md

# Make a Go call read in its package context

A suite already communicates its domain. Choose method names that disambiguate operations
still possible at that point. The name should make a wrong receiver or protocol easy to spot.

| Call in Users                          | Meaning                            |
| -------------------------------------- | ---------------------------------- |
| `tools.User()`                         | Prepared identity for this attempt |
| `tools.Builder.Rename("")`             | Intentional empty first name       |
| `tools.HTTPUsers().Update(...)`        | One HTTP mutation                  |
| `tools.GRPCUsers().GetMe(...)`         | Independent read over RPC          |
| `tools.Assert.HTTPEmptyNameError(...)` | Specific refusal contract          |

Keep the accessor visible when a local alias would merely rename the dependency. In
[the accepted case][rename-test],
`expected` earns its place. It is a copy whose first name changes independently of the
original fixture. In the rejected case, `original` captures the state that must survive.

## Distinguish creation from reuse

A method that creates a fresh actor each time needs a name that signals creation. A cached
fixture getter should preserve identity. Confusing these two makes it possible to update one
account and inspect another.

For a mixed protocol suite, avoid generic assertion names such as `Updated` or `Stored`. For a
narrow generated client keep the service’s established vocabulary. Read the test aloud and
check whether each call identifies the real action without expanding every package name into a
sentence.

[rename-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/rename_test.go

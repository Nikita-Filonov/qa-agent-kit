# How can a patch preserve an explicit zero?

In JSON an omitted field can mean “leave unchanged” while an empty string asks the service to
validate a specific value. Use a representation that can express both before constructing a
scenario.

[go/projects/users/builders/users.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/builders/users.go#L45-L47)

```go
func (Builder) Rename(name string) models.UpdateUserRequest {
	return models.UpdateUserRequest{FirstName: &name}
}
```

The [request model][users] uses a pointer and
`omitempty`. A non-nil pointer to an empty string still serializes that string. A nil pointer
omits the field. This representation alone cannot also distinguish an explicit JSON null. A
three-state API needs a presence-aware type or a deliberate raw encoding path.

## Derive variants without changing the base

The [patch exercise][builders-guide] derives disabled and
cleared variants before serializing each. A value receiver assigns new pointers without
writing through the original ones. Mutating a pointed-to value or reusing a map across copies
would break that guarantee.

Check the actual encoded body. A comparison of in-memory values cannot catch a wrong JSON tag.
Use semantic JSON comparison unless ordering or the exact bytes form part of the protocol.

## Keep generated data coherent

[Registration][builders-users] chooses credentials
once. Its create and login mappings reuse that identity. Generate them again during login and
every request may remain individually valid while the workflow fails. Compare the two requests
before investigating authentication. See [scenario data][test-data].

[users]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/models/users.go
[builders-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/builders/README.md
[builders-users]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/builders/users.go
[test-data]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/test-data.md

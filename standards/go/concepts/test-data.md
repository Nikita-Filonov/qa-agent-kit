# Which values belong to the case and which to setup?

Separate values chosen by the author from generated fields and facts assigned by the server.
Keep a scenario’s intended change visible. The same fixture can supply an initial profile to
several checks within the attempt.

[go/projects/users/tests/users/rename_test.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/rename_test.go#L13-L18)

```go
		expected := tools.User()
		expected.FirstName = "Grace"
		change := tools.Builder.Rename(expected.FirstName)

		response, err := tools.HTTPUsers().Update(cfg.Context.Raw, expected.ID, change)
		tools.Assert.HTTPUpdateUserResponse(response, err, expected)
```

The input name and expected name share one source. The other fields come from the prepared
profile. No value returned by the update replaces the expected profile. The
[current model][users] consists of strings, so
the value copy is sufficient. Revisit that assumption before adding a slice, pointer or map.

## Choose a source for each field

- Unique email protects a test-owned account from collisions.
- An explicit first name makes the accepted change observable. Validate a different initial
  value if the fixture starts generating names.
- The service assigns the ID. Require a usable value and keep it for HTTP targeting, RPC
  comparison and deletion.
- The password belongs to setup. Do not put it in a table name, step title or complete dumped
  request.

An identity mismatch between protocols can look like a stale write. Verify the same account
before judging the changed name. For a negative case, compare the stored state to the
pre-action snapshot. If a response changes the surname in addition to the requested first
name, comparing the full expected profile catches the extra write.

[users]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/models/users.go

# What should a case declare?

Read the case declaration as the report’s promise. A case defines what should happen under
known conditions. The runner supplies the common policy. The action gets a config for the
current attempt.

[go/projects/users/tests/users/rename_test.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/rename_test.go#L5-L23)

```go
func (s *suite) TestRename() {
	testCase := axiom.NewCase(
		axiom.WithCaseID("USERS-001"),
		axiom.WithCaseName("Renaming a user preserves the other fields across HTTP and gRPC"),
		axiom.WithCaseMeta(axiom.WithMetaStory("Update user"), axiom.WithMetaTag("smoke")),
	)

	s.RunCase(testCase, suiteToolset.Action(func(cfg *axiom.Config, tools suiteTools) {
		expected := tools.User()
		expected.FirstName = "Grace"
		change := tools.Builder.Rename(expected.FirstName)

		response, err := tools.HTTPUsers().Update(cfg.Context.Raw, expected.ID, change)
		tools.Assert.HTTPUpdateUserResponse(response, err, expected)

		stored, err := tools.GRPCUsers().GetMe(cfg.Context.RPC)
		tools.Assert.GRPCGetMeResponse(stored, err, expected)
	}))
}
```

The accepted case adds a smoke tag to the shared story. The sibling
[refusal action][rename-test] uses a
literal empty first name. It also checks the original account before and after the call. A
table of status codes would hide the reason for the second read.

## Reuse a body when the transition is the same

When the same accepted rename is exercised with several valid lengths, choose a case value
containing the name, inputs and expected effect. Use `WithCaseParams` and `GetParams[T]` if
the suite already shares a body through Axiom. Supply and retrieve the same type, including
pointer versus value. A local closure over an immutable variant can be sufficient for a small
table.

Use a distinct case when setup, trigger sequence or postconditions differ. In particular a
duplicate delivery requires history that a second standalone case cannot infer. Do not put a
live account or connection in case parameters. A fresh [attempt][retries] needs its own
prepared state.

Verify missing and explicit empty inputs independently. Inspect the serialized request and the
collected names. See
[Axiom case options](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/case) and
[parameter semantics](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/params).

[rename-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/rename_test.go
[retries]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/retries.md

---
rules:
  - Place steps around observable operations and domain checks so failures identify the action.
---

# What should a Go step contain?

A failed profile check should tell the reader whether the PATCH was rejected, the response was
malformed or the subsequent read returned an old name. A single step called “Verify response”
is too coarse. One step for each scalar getter makes the sequence hard to scan.

## Put the step where the evidence exists

[go/projects/users/assertions/users.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/assertions/users.go#L24-L29)

```go
func (a Assertion) step(name string, check func()) {
	a.cfg.Step(name, func() {
		a.cfg.Log(axiom.NewInfoLog(name))
		check()
	})
}
```

The [Users assertions][users] own the named
comparison and its log entry. The constructor binds Testify to `testallure.T(cfg)`. The caller
retains the operation, response and error. A failed exchange therefore cannot disappear inside
a second request made for reporting.

[go/projects/users/assertions/users.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/assertions/users.go#L31-L41)

```go
func (a Assertion) HTTPUpdateUserResponse(
	response httpclients.UpdateUserResponse,
	err error,
	expected models.User,
) {
	a.step("Check updated HTTP profile", func() {
		a.check.NoError(err)
		a.check.Equal(http.StatusOK, response.Status, response.Error.Detail)
		a.check.Equal(expected, response.Data.User, "updated user")
	})
}
```

Check the error before inspecting a success envelope. Require the expected status before
comparing the user. A single step can contain all three guards because they describe one HTTP
outcome. The independent gRPC read has its own failure point.

## Structure a multi-operation check

When the same reader must query two actors, a parent step can identify the subject and the
children can identify the actors. Inspect existing client steps first. If the parent and its
only child would both say “GET profile,” keep the one that can report the useful diagnostic.

| Need                                                 | Appropriate action                                                                  |
| ---------------------------------------------------- | ----------------------------------------------------------------------------------- |
| Construct a prerequisite now                         | Use `cfg.Setup` if that phase needs a name                                          |
| Describe a business observation                      | Use `cfg.Step` around the observation or its check                                  |
| Release an acquired entity at the end of the attempt | Return a fixture cleanup and call `cfg.Teardown` inside it if a named release helps |
| Record a failed comparison                           | Fail the active test handle through the [assertion adapter][assertions]             |

All three named actions execute when called. Moving `cfg.Teardown` from a returned callback to
the constructor can delete an account before the test uses it. Setup and teardown have their
own [runtime callbacks][runtime]. A step hook alone cannot count every phase.

## Check work independently of labels

The [profile exercise][profile-test] counts
`GetMe` calls. A duplicate read inside the same step should fail that count even if the step
tree is identical. Conversely, changing a label should not alter the number or order of
requests.

For a missing baseline, stop before the dependent comparison. For an early login failure, the
report should identify setup and any attempted cleanup. No update should appear. Use safe
operation names and retain per-attempt evidence when several cases run together.

[users]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/assertions/users.go
[assertions]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/assertions.md
[runtime]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/runtime.md
[profile-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/expectations/profile_test.go

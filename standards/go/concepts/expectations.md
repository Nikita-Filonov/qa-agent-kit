# Does this check need a fresh observation?

A successful PATCH can echo the submitted name even when persistence fails. The business
promise may require a second observation. A named expectation helps when several cases share
that read and its interpretation.

[go/concepts/expectations/profile.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/expectations/profile.go#L21-L27)

```go
func (e ProfileExpectation) VerifyPersisted(cfg *axiom.Config, expected models.User) {
	cfg.Step("Read the persisted profile over gRPC", func() {
		response, err := e.Reader.GetMe(cfg.Context.RPC)

		assertions.New(cfg).StoredProfile(response, err, expected)
	})
}
```

The expectation receives a narrow reader. The
[assertion][profile] accepts a returned message
and compares the fields. The
[focused test][expectations-guide] counts reads so a
hardcoded success cannot quietly remove the observation. A wrong profile should fail even when
the count is right.

## Prefer a direct check when it tells the story

In [Users][rename-test], the gRPC call in
the case makes the independent read particularly visible. The assertion checks the profile. A
separate expectation wrapping that single call is optional. For a common account invariant
involving several observations, a named expectation can remove repeated sequencing and
preserve diagnostics.

If the read is eventually consistent, give waiting its own [workflow][workflows] with an
explicit deadline and terminal predicate. Passing the expected name into a loop that retries
until equality can erase a meaningful rejection.

## Separate acceptance from persistence

Follow both case bodies in
[the rename suite][rename-test]. The source
of the expected value changes with the operation.

| Evidence | Accepted name                                                  | Rejected empty name                         |
| -------- | -------------------------------------------------------------- | ------------------------------------------- |
| Before   | Original registration with a unique ID                         | Check current profile against registration  |
| Request  | Send only the new first name                                   | Send an explicit empty first name           |
| HTTP     | 200 and the intended complete profile                          | 422 and the expected validation detail      |
| RPC      | Same identity and original untouched fields, with the new name | Same profile as before the rejected request |

Derive the intended name from the test. A check that copies the name out of the PATCH response
and compares it with the next GET will pass if both endpoints expose the same incorrect name.
Likewise, two empty profiles could compare equal if the test never checked the initial
identity.

The [focused reader][profile-test] returns a
scripted ID and first name. That exercise establishes that the expectation performs a read and
checks those fields. The
[live assertion][users] also checks email,
last name and middle name. Keep the scope of each guarantee explicit when promoting a small
example to a suite.

## Preserve the first useful difference

A rejection that deletes the profile should fail at the read or missing profile. A rejection
that clears the name should fail at the name. A successful PATCH that only echoes the request
should fail when the persisted result is read. Report the read and the comparison together so
these failures remain distinguishable without logging authorization metadata.

## Review the evidence

Return the original name for the correct ID. Then return the correct name for a different ID.
The first variant tests persistence and the second tests identity. A diagnosis should
distinguish them. For a contract promising only acknowledgement, do not impose immediate
read-after-write consistency.

[profile]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/assertions/profile.go
[expectations-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/expectations/README.md
[rename-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/rename_test.go
[workflows]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/workflows.md
[profile-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/expectations/profile_test.go
[users]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/assertions/users.go

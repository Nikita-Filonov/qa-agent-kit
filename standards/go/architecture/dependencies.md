---
rules:
  - Pass typed inputs and standard contexts to clients. Resolve Axiom dependencies in the test setup.
---

# Where should Axiom stop and application code begin?

An Axiom fixture can resolve a runner resource, request an attempt token and return an
authenticated client. The client itself can accept a standard context and typed input. A
focused transport test can then invoke that same client without constructing an Axiom runner.

[go/projects/users/fixtures/clients.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/fixtures/clients.go#L34-L41)

```go
func newPrivateHTTPUsers(cfg *axiom.Config) (httpclients.UsersClient, func(), error) {
	client := transport.HTTP{
		Client:  resources.HTTP.Get(cfg.Runner),
		BaseURL: resources.Config.Get(cfg.Runner).HTTPURL,
		Token:   AccessToken.Get(cfg),
	}
	return httpclients.UsersClient{Transport: client}, nil, nil
}
```

The HTTP pool comes from the runner. The token comes from the attempt. The client value
combines them. A shared client with a mutable token would let the last login change the next
request in another case.

## Trace dependency lookup

[Suite tools][suite-tools] resolve
capabilities. [Account setup][accounts] owns
creation and cleanup. [Transport][http] knows
how to send a request. Neither the transport nor the domain client needs to resolve a case
fixture.

A reporting assertion legitimately takes the current test handle. A workflow that only chains
two calls can take a narrow client interface and `context.Context`. Pass a full config only to
a component that really needs runner facilities.

## Reuse an actor without importing a suite

For a [payment tied to a user][project-structure], register the existing
account and token definitions on the new runner. Give the payment fixture the token from the
same attempt and the payment endpoint from a lazy resource. A test can obtain the expected
account ID directly from the account fixture. A second registration call to the service inside
the payment client would create a different actor.

Trace one request through a recording transport. Its target must be the payment host and its
actor must match the account used for the expectation. A check of the bearer header's presence
alone misses a token from a different account. Use distinct synthetic tokens in a local probe
and keep live credentials out of diagnostics.

## Verify decoupling

Exercise the
[client against a local HTTP server][clients-guide]. It
should expose the validation response without fixture registration, plugin installation or
access to the real account server. Next run a public case without the private fixture. If
binding starts login, inspect [toolset construction][toolsets].

[suite-tools]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite_tools.go
[accounts]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/fixtures/accounts.go
[http]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/transport/http.go
[project-structure]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/architecture/project-structure.md#add-a-second-suite
[clients-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/clients/README.md
[toolsets]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/toolsets.md

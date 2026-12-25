# How much of a response should the caller receive?

A fixture registering a user only needs an ID to proceed. A test of registration needs the
returned user. Design the client around the operation, then let setup extract the facts it
owns.

[go/projects/users/clients/grpcclients/users.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/clients/grpcclients/users.go#L16-L23)

```go
func (c UsersClient) Create(
	ctx context.Context,
	request *v1.CreateUserRequest,
) (*v1.GetUserResponse, error) {
	ctx, cancel := c.Transport.Context(ctx)
	defer cancel()
	return c.Service.CreateUser(ctx, request)
}
```

Here the generated Users service owns the method contract. A separate
[authentication client][authentication]
exposes login. The
[token fixture][fixtures-authentication] handles an
absent token as a setup error. Returning a string directly from the client would make a
malformed successful login hard to inspect.

## Follow the caller’s failure path

| Caller               | Required evidence                                            |
| -------------------- | ------------------------------------------------------------ |
| HTTP rejection test  | Status and typed error, with decoding failure separate       |
| Profile read test    | Complete message, including possible missing user            |
| Registration fixture | Usable identity and enough information for cleanup           |
| Authenticated update | Explicit target, request values and actor-specific transport |

A low-level client may expose a raw response for a deliberately malformed payload. Add this
path when the typed operation would lose evidence, for example an invalid JSON body or
duplicate header. Do not infer raw-body coverage from equality of a decoded struct.

Run the [HTTP client exercise][clients-guide]. Change an
explicit empty field to an omitted one. The response should distinguish them. See
[HTTP decoding][http] and [RPC ownership][grpc].

[authentication]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/clients/grpcclients/authentication.go
[fixtures-authentication]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/fixtures/authentication.go
[clients-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/clients/README.md
[http]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/transport/http.md
[grpc]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/transport/grpc.md

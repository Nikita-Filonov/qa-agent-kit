# Where does an HTTP error become a domain result?

The HTTP transport executes a request and owns its response body. It can know the base URL,
authentication scheme, JSON encoding and context. Only the endpoint knows which success and
error envelopes are meaningful.

## Follow a PATCH

[go/projects/users/clients/httpclients/users.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/clients/httpclients/users.go#L27-L38)

```go
	response, err := c.Transport.DoJSON(ctx, http.MethodPatch, path, request)
	result := UpdateUserResponse{Status: response.Status}
	if err != nil {
		return result, err
	}

	if response.Status >= http.StatusBadRequest {
		err = json.Unmarshal(response.Body, &result.Error)
	} else {
		err = json.Unmarshal(response.Body, &result.Data)
	}
	return result, err
```

The [Users transport][http] reads and closes
the response. The endpoint chooses the representation. The
[assertion][users] checks the exact status
and the expected branch. An HTTP refusal with a valid payload reaches the caller as a result.
In the [truncation test][truncated], the server sends fewer bytes than its declared
`Content-Length`. The client reports both HTTP 422 and `io.ErrUnexpectedEOF`. A complete
HTTP body containing incomplete JSON fails later during decoding.

| Failure        | Inspect first                                                             |
| -------------- | ------------------------------------------------------------------------- |
| No connection  | Request construction, transport error and caller deadline                 |
| Valid 422      | Exact status, validation reason and unchanged state                       |
| 422 with HTML  | Content and decode failure. Check whether the request hit an intermediary |
| Unexpected 200 | Status mismatch even if the user document parses                          |

This example expects JSON bodies on the supported paths. A 204 endpoint must handle an empty
body explicitly. A redirect test also needs an appropriate redirect policy. A download may
require a streamed body with explicit caller ownership. Avoid growing a generic PATCH
abstraction to cover these unrelated operations.

## Check what decoding can hide

Go's `encoding/json` can match struct fields case-insensitively. A response with
`FirstName` can populate a field tagged `firstName`. When exact spelling matters,
check the required key in the response bytes with a JSON-aware assertion before relying
on decoded values. Allow extra fields when the contract permits them.

A rejected update can reset a record to its creation defaults. Use a documented update
to change the record first. Read it back, attempt the rejected update and compare the
result with that saved state. If only the default is reachable, note that a reset would
escape the check.

## Exercise the real wire path

The [local server][clients-guide] accepts `PATCH /users/42`.
An explicit empty first name earns the expected 422 and error detail. An absent name takes the
400 branch. A wrong route can produce a plain-text 404, so JSON decoding may fail too. Keep
the status available alongside the decoding error. See
[net/http](https://pkg.go.dev/net/http).

[truncated]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/clients/users_test.go
[http]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/transport/http.go
[users]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/assertions/users.go
[clients-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/concepts/clients/README.md

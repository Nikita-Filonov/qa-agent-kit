# Users · Axiom, HTTP and gRPC

The [runner](tests/runner.go) owns [shared connections](resources/transport.go).
The [toolset](tests/users/suite_tools.go) binds a builder and Allure assertions.
Only the first call to `User()` or a private client registers an account.
The [clients](fixtures/clients.go) share one token per attempt.

The [account fixture](fixtures/accounts.go) registers its cleanup before
[login](fixtures/authentication.go) requests a token. If login fails, cleanup
tries once more on a fresh deadline. A persistent outage is reported as a cleanup error.

[Rename tests](tests/users/rename_test.go) update the first name through HTTP and
read the profile back through gRPC. A successful rename preserves the other fields.
An empty name must return 422 and leave the original profile intact.

## Start the server

Use Go 1.26. The command below starts the server with an in-memory database and
generates a fresh signing key for this run.

```bash
git clone --depth 1 --branch v1.1.0 https://github.com/Nikita-Filonov/api-go-autotests-server.git target
cd target
DATABASE_URL=:memory: HTTP_ADDR=127.0.0.1:8200 GRPC_ADDR=127.0.0.1:9200 \
  JWT_SECRET_KEY="$(openssl rand -hex 32)" go run ./cmd/server
```

## Run the tests

Open a second terminal in this example’s directory. The `-count=1` flag prevents
Go from reusing a cached result. Check that `USERS_HTTP_URL` and
`USERS_GRPC_ADDRESS` point to this server or leave both unset for the local defaults.

```bash
go test -count=1 -v ./tests/...
```

The [assertions](assertions/users.go) report failures through the Axiom Allure
adapter. Results appear under `tests/users/allure-results/`. Move previous results
aside before a rerun. Stop the server with Ctrl+C to discard its in-memory SQLite database.

Based on [go-api-autotests](https://github.com/Nikita-Filonov/go-api-autotests)
using [Axiom v1.26.0](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0).

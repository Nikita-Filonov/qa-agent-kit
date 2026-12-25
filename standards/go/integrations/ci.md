---
rules:
  - After Go changes, check `gofmt` and `go vet`. Preserve build tags and run live tests with `-count=1`.
---

# Which Go checks require a live server?

Run the commands from the [module root][go]. If local and CI
results differ, compare `go version`, `go env GOMOD GOWORK`, replacements and build tags.

## Run the right command for the claim

| Command from `examples/go`                          | Evidence                                                   |
| --------------------------------------------------- | ---------------------------------------------------------- |
| `gofmt -l .`                                        | Lists candidates. The job must check the output is empty   |
| `go vet ./...`                                      | Static diagnostics across the selected packages            |
| `go test -count=1 ./concepts/...`                   | Focused packages, including a loopback HTTP server         |
| `go test -race -shuffle=on -count=3 ./concepts/...` | Repeated execution with race detection on a supported host |
| `go test -count=1 -v ./projects/users/tests/...`    | Live path after provisioning [Users][users-guide]          |

`go test ./...` also runs Users. To run just the small examples, select `./concepts/...`.
The HTTP example starts its own local server. For Users, start a separate server for the
job and wait for both HTTP and gRPC before running the suite.

## Protect the verdict

If someone removes a [suite registration][suites], the package can still
pass. Check the output of `go test -v` or `go test -json` for both `Rename` and
`RejectEmptyName`. A skipped method has a different outcome from a missing one.

On failure, keep the report, stop the server started by the job and preserve the exit
code from `go test` even when the report upload succeeds.

[go]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/go.mod
[users-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/README.md
[suites]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/suites.md

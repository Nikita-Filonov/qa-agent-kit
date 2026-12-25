# Go concepts

Run with Go 1.26 from this directory. The examples share the [module](../go.mod)
and Axiom v1.26.0 with [Users](../projects/users/). Only the HTTP example opens
a loopback listener. No application server is needed.

```bash
go test -count=1 ./...
go test -count=1 -v ./toolsets
```

## Find an example

| Topic                         | Question                                                |
| ----------------------------- | ------------------------------------------------------- |
| [Clients](clients/)           | What crosses the HTTP or gRPC client boundary?          |
| [Builders](builders/)         | Can a derived request change the original patch?        |
| [Assertions](assertions/)     | Where should the status and profile be checked?         |
| [Fixtures](fixtures/)         | When does this test’s file disappear?                   |
| [Resources](resources/)       | How long do two cases share a store?                    |
| [Toolsets](toolsets/)         | Can a public case bind tools without creating a cart?   |
| [Runners](runners/)           | How do you add a smoke tag to exactly one case?         |
| [Suites](suites/)             | Which suite methods will actually run?                  |
| [Workflows](workflows/)       | Which operation must stop after a failed cart creation? |
| [Expectations](expectations/) | Did the test actually read the profile after the write? |

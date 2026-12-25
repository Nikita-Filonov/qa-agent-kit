# Keep the operation under test visible

Arrange → Act → Assert explains who owns each line. A reader should see what already exists,
what changes it and which observations distinguish success from a plausible defect. A blank
line is often enough to mark a transition.

## A rejected rename

[go/projects/users/tests/users/rename_test.go](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/rename_test.go#L33-L41)

```go
		original := tools.User()
		before, err := tools.GRPCUsers().GetMe(cfg.Context.RPC)
		tools.Assert.GRPCGetMeResponse(before, err, original)

		response, err := tools.HTTPUsers().Update(cfg.Context.Raw, original.ID, tools.Builder.Rename(""))
		tools.Assert.HTTPEmptyNameError(response, err)

		after, err := tools.GRPCUsers().GetMe(cfg.Context.RPC)
		tools.Assert.GRPCGetMeResponse(after, err, original)
```

The first read proves that this account exists with the expected profile. The PATCH is the
single write. The error explains the refusal. The last read catches a server that writes an
empty name and still returns the documented error.

If a fixture already returns a verified, independent snapshot, another before-read may be
redundant. Keep it when the precondition itself is at risk, for example when two transports
might point at different environments.

## When a second action belongs

[Replay][test-reservation-idempotency]
needs a first reservation, an observed balance, a second delivery and evidence that processing
reached it. Separate tests would lose the identity and history that define the defect. Keep
both actions visible.

Two unrelated validation errors can be selected independently. Give them separate case IDs or
parameters. Do not turn a list of variants into a loop whose first assertion stops every later
case.

## Read a failing trace backwards

Locate the first operation that did not meet its contract. If login failed, a rename should
never appear in the trace. If the first publication failed, a later timeout should not replace
that cause. A report step such as “Act” rarely adds information. Name the client operation or
the domain check. In a [Go report][steps] the update and its readback
must be distinguishable. In a
[polling report][allure] ten
reads can belong to the same observation.

[test-reservation-idempotency]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/tests/warehouse/test_reservation_idempotency.py
[steps]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/steps.md
[allure]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/integrations/allure.md#keep-a-polling-failure-readable

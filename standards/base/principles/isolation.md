---
rules:
  - Register cleanup as soon as you have the resource handle, before the next operation can fail.
---

# Who may change or remove this state?

Two tests can have separate clients and still edit the same account. Identify who creates
the account, which tests use it and who deletes it after the last read.

## Plan for partial setup

1. Acquire the smallest resource that can be released independently.
2. Capture the stable handle returned by the owner.
3. Register cleanup before the next fallible operation.
4. Release dependents before the credentials, connection or server they need.
5. Preserve the initiating failure and report cleanup errors separately.

The [Go account][accounts] exists before
login. If deletion depended solely on a successful session fixture, a transient failure during
login would leak it. The account owns deletion and can request fresh credentials during
cleanup. Persistent authentication failure still needs a visible cleanup error.

## When ordinary deletion cannot work

A create request can time out after the server saves the record. If the API supports lookup
by a unique request key, use that key to recover the ID. Deleting the newest record could
remove another test’s data. If there is no reliable lookup, use records with a known expiry
or an isolated database that the run can discard.

A fresh browser context isolates cookies. It does not undo a shared profile change. Likewise a
per-case broker group isolates consumption state while records remain in shared topics.

## Verify ownership

Seed one control record. Acquire a second record through the fixture and fail the next setup
step. After teardown the second record must be gone and the first must still be readable.
Repeat with a failed action to cover the normal handoff to teardown. Zero total records is
meaningful only in a private store with an empty baseline. For concurrent runs, see
[parallelism][parallelism].

[accounts]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/fixtures/accounts.go
[parallelism]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/base/principles/parallelism.md

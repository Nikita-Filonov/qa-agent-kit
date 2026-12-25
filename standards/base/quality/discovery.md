---
rules:
  - Trace a nearby case from setup to assertion. Compare local selection with CI when available.
---

# Find the contract before editing a test

Start with a passing case for the same operation. Follow one input from setup through the
request to the first assertion. If the request fails, which fixture removes the test data?

If no case exists, start from the accepted contract and the closest use of the same runner.
If CI is absent, derive a local command from the runner configuration. Label it unverified
until you can confirm the selected case IDs.

## Resolve conflicting evidence

| Question                         | Source to check first                                                       |
| -------------------------------- | --------------------------------------------------------------------------- |
| What should the user observe?    | Accepted requirement and versioned service contract                         |
| What runs and in what order?     | Resolved dependency, runner configuration, hooks and explicit registrations |
| Where should the change live?    | Repository instructions, nearby tests and callers of the shared owner       |
| Can this environment be changed? | Test environment rules and ownership of the data                            |
| What actually happened?          | Fresh execution, recorded requests and resulting state                      |

Suppose the [duplicate registration test][test-registration]
gets 201 instead of 409. Compare the IDs in both requests. If the second request used a
fresh ID, the server correctly created another user. If the IDs match, check the deployed
version against the contract.

## Map the smallest change

For a missing [Users][suite-test] case,
inspect registration before touching transport. For a missing
[Orders][pytest] case, compare directory
selection and markers with collected node IDs. In both, find the first point where the
expected case disappears.

## Follow one name into execution

In [Users][suite-test], `RejectEmptyName`
is a registration label. The method is `TestRejectEmptyName`, and the
[case declaration][rename-test] supplies
another name and ID. A search for the case ID alone misses the registration. Follow the method
reference from the suite root and verify the selected subtest path.

In [Orders][pytest], `consuming` selects both
reservation behavior and replay. Follow the parameter source and compare
the node IDs from `python -m pytest --collect-only -q -m consuming`. A case can vanish because
a shared parameter changed even when the test method is untouched.

If the test runs and fails, [find the first operation that went wrong][debugging].

[test-registration]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/tests/users/test_registration.py
[suite-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite_test.go
[pytest]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/pytest.ini
[rename-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/rename_test.go
[debugging]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/base/quality/debugging.md

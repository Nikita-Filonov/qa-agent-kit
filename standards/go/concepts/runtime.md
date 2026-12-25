# When is an attempt really finished?

Suppose a case's last step passed and the process failed. An account deletion may have failed
during fixture cleanup. A later Go cleanup may have failed after the reporter closed its
result. The point where an observer runs determines which of these it can see.

## Follow a selected attempt

For [Axiom v1.26.0](https://github.com/Nikita-Filonov/axiom/tree/v1.26.0/docs/runtime),
distinguish the following boundaries.

| Point               | Evidence available                                            | Still outstanding                                          |
| ------------------- | ------------------------------------------------------------- | ---------------------------------------------------------- |
| Plugin installation | Selected policy and callback registration                     | A planned case might never execute                         |
| Test wrapper enters | Active attempt and decorated test handle                      | Setup and the action                                       |
| Action returns      | Business operations reached so far                            | After-hooks and fixture cleanup                            |
| Test wrapper exits  | After-hooks and fixture cleanup have run on the ordinary path | Native children and Go cleanup may still affect the result |
| `case.finish`       | The execution phase has ended                                 | Final disposition of the subtest                           |
| Attempt sink        | Terminal attempt outcome and retry decision                   | Other attempts or packages may still fail                  |

A declarative skip follows a separate path. The selected test wrapper runs, but the
continuation skips before the normal hooks and body. An excluded case runs no test wrapper.
For reporting, distinguish “selected and skipped” from “never selected.”

## Pick the callback by what it must change

A step wrapper can measure an operation. A log sink observes a log entry. An attempt sink can
aggregate completed outcomes. An event carrying a finish timestamp is a poor substitute for
the final verdict.

A wrapper surrounds the continuation. Call it exactly once on every path where the operation
should run. Starting a timer during installation includes planning and may create a phantom
measurement. Repeating the continuation on error can repeat a business write. Register an
observer when it only needs evidence.

Earlier action wrappers surround later ones. For wrappers A then B, a normal step runs A
entry, B entry, the action, B exit and A exit. Sinks receive notifications in registration
order. Keep mutable counters scoped to the attempt or synchronize them. The `cfg.Attempt`
snapshot inside the action has no final `Outcome`. The attempt sink receives a separate value
with the outcome and can run after the test handle has finished. Store the outcome and leave
assertions, attachments and cleanup registration on their valid execution paths.

## Determine which observer missed the failure

1. Start with the [Users runner][runner]. Find
   the installed adapters and the
   [assertion handle][users].
2. Fail a comparison in a local test double. Check the named step, native result and attempt
   outcome.
3. Let the action pass and fail fixture cleanup. The action step can still be green. Inspect
   the enclosing result.
4. Move the controlled failure to native `testing.T.Cleanup`. Compare the process exit and
   terminal attempt with [the Allure result][allure]. A result already
   written cannot reflect later work.

Keep a single [reporting owner][reporting] for the same evidence. A
second sink can count the same event twice without a second request.

[runner]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/runner.go
[users]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/assertions/users.go
[allure]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/integrations/allure.md
[reporting]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/base/quality/reporting.md

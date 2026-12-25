# Where should the next Go file go?

Use the package as the unit of access and the file as the unit of navigation. A reviewer
looking for why a case never ran should find registration without reading the client
implementation.

## One directory, four responsibilities

| File in Users                 | Look here for                                    |
| ----------------------------- | ------------------------------------------------ |
| [suite_test.go][suite-test]   | Native Go entry and explicit method registration |
| [suite.go][suite]             | Suite type and runner composition                |
| [suite_tools.go][suite-tools] | Typed capabilities and first lookup              |
| [rename_test.go][rename-test] | Accepted and rejected variants of one operation  |

Keeping the two rename methods together makes their different postconditions easy to compare.
A larger suite might split runner composition into another file when it has its own
substantial logic. Adding one more variant rarely warrants another package.

## Place the next operation

In the [proposed Payments suite][project-structure], keep accepted and
declined authorizations in `authorize_test.go`. Add `void_test.go` for canceling an existing
authorization. The latter requires a real authorization ID. Have its setup obtain a fresh one
for each attempt. A value stored by the accepted case would make cancellation depend on
selection and test order.

If both operations need to read the receipt, put the read on the client. If two suites must
create and release an authorization, share the fixture in a normal Go file. Keep the suite's
registration and method names local. Reviewing a new test should reveal both the registration
change and the assertion that distinguishes its outcome.

## Check build boundaries

Go includes `_test.go` files for test builds. Code imported by sibling packages must be
available to those packages in normal builds. If a shared helper disappears outside one test
package, check its suffix and build constraints before exporting additional symbols.

After a move, format both files, run the affected package and inspect registered paths. A
method copied under a new name can compile while the registration still points to its
predecessor. See [suite checks][suites].

[suite-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite_test.go
[suite]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite.go
[suite-tools]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/suite_tools.go
[rename-test]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/tests/users/rename_test.go
[project-structure]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/architecture/project-structure.md#add-a-second-suite
[suites]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/concepts/suites.md

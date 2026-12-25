# What must work before the second scenario?

Start with one operation whose response can look correct while its effect is wrong. A checkout
can return the right total after requesting the wrong SKU. A profile update can echo a name it
never stored. Either defect gives the first test a purpose and tells you which dependencies it
actually needs.

## Establish the execution boundary

Find the command a fresh checkout can run. In an existing repository, locate its working
directory, selected dependencies, startup requirements, test discovery and output paths. Reuse
those owners. In a new suite write down which parts run in process and which must be
provisioned.

| Question                      | [Checkout][checkout-guide]                   | [Users][users-guide]                                      |
| ----------------------------- | -------------------------------------------- | --------------------------------------------------------- |
| What starts the case?         | pytest collects the quote test               | Go selects `TestUsers` and Axiom runs a registered method |
| What stays real?              | Request validation, handler and HTTP adapter | HTTP write and gRPC observation against one server        |
| What can the test control?    | A pricing response and the recorded requests | A newly registered account and a deliberate patch         |
| Who releases the state?       | Client contexts and a fresh stub per test    | Account cleanup, runner resources and the server owner    |
| What could look like success? | Correct amount from the wrong price lookup   | A successful response echoing an unpersisted change       |

## Add only the pieces required by the first case

1. **Select the environment.** Validate addresses, units and required configuration before
   opening a connection. A negative configuration test should stop before a real write.
2. **Choose one observable operation.** Provide its client and the minimum typed inputs.
   Preserve error responses needed by the next refusal case.
3. **Assign ownership.** Give the connection pool, account and each test double a lifetime.
   Record how cleanup becomes possible when setup fails halfway.
4. **Choose independent evidence.** Compare the outbound SKU with the input or read the stored
   profile from another surface. Include the expected value in the first useful failure.
5. **Wire discovery and results.** Select one case by name. Select its sibling separately.
   Inspect the actual executed identities and the process exit status.

Use the [Python project layout][project-structure] for
independent pytest roots and the [Go module guide][architecture-project-structure]
for package and runner ownership.

## Rehearse failure before expanding

| Probe                                                   | What should happen                                         | A failure that would mislead you                   |
| ------------------------------------------------------- | ---------------------------------------------------------- | -------------------------------------------------- |
| Remove a required fixture or registration in a copy     | Setup fails or the expected identity disappears            | Job accepts an empty selection                     |
| Let the first acquisition succeed and the next one fail | Original failure survives and the first object is released | Cleanup error replaces the initiating cause        |
| Return a plausible but wrong value                      | Domain comparison identifies the wrong field               | Fixture rejects the input before the action        |
| Run the same case twice                                 | Separate records, no stale evidence                        | Second run reuses cached output or a prior account |

Finish the first route from command to [report][reporting]. Add another protocol, a
workflow or shared configuration when a second concrete requirement justifies it. A directory
for every potential future layer adds little to that first review.

[checkout-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/checkout/README.md
[users-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/go/projects/users/README.md
[project-structure]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/architecture/project-structure.md
[architecture-project-structure]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/go/architecture/project-structure.md
[reporting]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/base/quality/reporting.md

# Test automation standards

Which defect could still ship if this test passed? Use that question to pick a standard. Each
topic explains a decision, its consequences and a way to check the result. The
[examples](../examples/README.md) show the same choices in runnable code.

| Start here                   | Use it for                                                                       |
| ---------------------------- | -------------------------------------------------------------------------------- |
| [Base](base/README.md)       | Choosing a boundary, owning test state, defining evidence and reviewing a change |
| [Python](python/README.md)   | pytest, protocol clients, asynchronous work, UI components, load and reporting   |
| [Go and Axiom](go/README.md) | Runner composition, attempt lifetimes, toolsets, HTTP, gRPC and reporting        |

Starting a suite? Use the [first working scenario](base/quality/project-setup.md) to check the
entire path from discovery to [reporting](base/quality/reporting.md).

## Follow one decision

| Problem                                | Design question                                                    | Implementation                                      |
| -------------------------------------- | ------------------------------------------------------------------ | --------------------------------------------------- |
| Replay looks harmless on an early read | [What proves completion?](base/principles/eventual-consistency.md) | [Kafka positions](python/concepts/clients/kafka.md) |
| Deletion takes a neighbor with it      | [Which facts must survive?](base/principles/assertions.md)         | [List checks](python/ui/components.md)              |
| Invalid input reaches pricing          | [Who records the call?](base/levels/isolation.md)                  | [HTTP doubles](python/concepts/mocks.md)            |
| PATCH drops an empty name              | [Who owns input variation?](base/principles/test-data.md)          | [Go builders](go/concepts/builders.md)              |
| Login fails after registration         | [Who releases the account?](base/principles/isolation.md)          | [Go fixtures](go/concepts/fixtures.md)              |

Trace a complete case in
[Orders](../examples/python/projects/orders/tests/warehouse/test_reservation_idempotency.py),
[Tasks](../examples/python/projects/tasks-ui/tests/tasks/test_tasks.py) or
[Checkout](../examples/python/projects/checkout/tests/checkout/test_quote.py). To study one
dependency in isolation, compare the [Go HTTP test](../examples/go/concepts/clients/README.md)
with the [pytest fixture exercise](../examples/python/concepts/fixtures/README.md).

## How strongly does a rule apply?

| Kind                    | Example                                                         | What to do in an existing project                              |
| ----------------------- | --------------------------------------------------------------- | -------------------------------------------------------------- |
| Framework contract      | A successfully resolved Axiom fixture is cached for the attempt | Check the installed version and its documented behavior        |
| Engineering requirement | A wait for a remote decision needs a finite budget              | Preserve the guarantee, including time spent in each call      |
| Recommendation          | A Python `*_api` method can expose the raw HTTP response        | Prefer an existing equivalent that preserves the same evidence |
| Project convention      | Request schemas live next to the client or in a domain package  | Follow the nearest maintained example                          |

A file name in this repository describes one working layout. When adding a scenario, first
read the target project's instructions, inspect its pinned dependencies and trace a sibling
test. Propose a wider change only when you can show the defect or cost it addresses.

## Maintaining the guide

Give each decision one home. Keep index links relative. In articles, link other standards
and examples through `https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/<path>`.
Use reference links for prose and tables. This preserves navigation when an article ships
alone. Each workflow links its required files locally and lists them in `skill.yaml`.

Keep examples synthetic. For a verbatim excerpt, put an inline GitHub source link with a
line range directly above the fenced block. Include the decorators, preserve
indentation and update the range when the source moves. Align the pipes in each table in the
Markdown source. Escape literal pipes inside cells.

From the repository root run
`uv run pytest qa_agent_kit/tests/suites/content/test_standards.py -q`. These checks run
offline. Run the affected [concept or project](../examples/README.md) separately when changing
an example or a claim about its behavior.

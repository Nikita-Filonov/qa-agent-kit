# Show a defect that the proposed test could miss

Start with the promise in the test name. Read the assertions first. Trace each expected value
back to its source and each observed value to the action that produced it. Review changed
shared helpers through callers with different outcomes.

## A review finding that can be reproduced

Imagine checking only that a neighboring task survives a deletion. A frontend that never
refreshes its list would pass. Before filing that finding, open the page and component
methods. The real test may already enforce a stronger condition.

## Tell a missing check from a hidden one

Read the
[Tasks scenario][test-tasks] through
all three observations. The target must leave the DOM, the remaining list must match, and the
recorded deletion must target the intended ID.

| Suggested change           | Existing evidence                    | Review decision                   |
| -------------------------- | ------------------------------------ | --------------------------------- |
| Repeat the row count       | [List][task-list] checks length      | No new coverage                   |
| Check the remaining title  | [Row][task-view] checks ID and title | Trace the expected value to setup |
| Check only that DELETE ran | [Log][tasks] checks all targets      | A duplicate could now pass        |
| Check persistence          | [Routes][mocks] bypass storage       | Use a real backend for this claim |

A useful review comment names the input that would fool the test. For example, if the
request log contains two identical DELETEs, checking only the last target still passes.
The existing list comparison catches both calls.

## Walk the failure paths

- Could the case disappear through markers, build tags, suite registration or filtering?
- Can a setup action satisfy a later assertion before the real trigger runs?
- Does a wait discard the first correlated failure? Could a retry create another entity?
- Does an error check distinguish the requested refusal from any other failure with that
  status?
- If preparation stops halfway, which objects remain and whose state can teardown affect?

Report the location, triggering input, observed or predicted failure and smallest correction.
Distinguish an executed probe from a reasoned risk. A preference for another folder or method
name needs a separate rationale. Follow the
[abstraction test][abstraction-boundaries] before requesting another layer.

[test-tasks]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/tests/tasks/test_tasks.py
[task-list]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/components/task_list.py
[task-view]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/components/task_view.py
[tasks]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/assertions/tasks.py
[mocks]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/fixtures/mocks.py
[abstraction-boundaries]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/base/architecture/abstraction-boundaries.md

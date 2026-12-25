# QA examples

Pick a scenario and run the commands from its directory. Each Python example uses
[uv](https://docs.astral.sh/uv/) with Python 3.12 and its own dependencies. The Go
examples share [one module](go/go.mod) with Go 1.26 and Axiom v1.26.0.

## Projects

| Example                                 | What the tests check                                                                          | Local setup          |
| --------------------------------------- | --------------------------------------------------------------------------------------------- | -------------------- |
| [Orders](python/projects/orders/)       | An HTTP order becomes a Kafka record. Replaying it reserves stock only once.                  | Docker Compose       |
| [Chat](python/projects/chat/)           | A duplicate ID leaves the profile intact. Two WebSocket peers see the same message.           | Uvicorn              |
| [Checkout](python/projects/checkout/)   | Pricing failures reach the caller correctly. Invalid carts never call pricing.                | In process           |
| [Courses](python/projects/courses/)     | A course survives a gRPC round trip. Invalid requests return the expected status and details. | gRPC and SQLite      |
| [Tasks](python/projects/tasks-ui/)      | The selected task disappears from the DOM and its neighbor stays.                             | Chromium             |
| [Chat load](python/projects/chat-load/) | Each Locust user reads its own registered profile.                                            | Chat server          |
| [Users](go/projects/users/)             | A profile change over HTTP is visible over gRPC. A rejected change leaves the profile intact. | Go server and SQLite |

## Small examples

Choose a question in [Python](python/concepts/) or [Go](go/concepts/). Each topic
links a focused test to the full project and suggests a change to try locally.
For example, follow a [locator](python/concepts/elements/) through a
[component](python/concepts/components/) to a [page](python/concepts/pages/),
or compare [fixture](go/concepts/fixtures/) and [resource](go/concepts/resources/)
lifetimes before [binding tools](go/concepts/toolsets/).

## Running a suite

Run each project separately. In a Python pytest project, use `-m regression` to run
the complete suite. For Allure results, pass a fresh directory to `--alluredir` on
each run. See the [Orders command](python/projects/orders/README.md#run-locally)
for an example with four workers.
Cloned applications and generated reports stay in ignored directories.

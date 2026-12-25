# Python concepts

Each topic runs without an application server. The client tests use scripted
transports. The UI examples run local HTML in Chromium. For real service
boundaries, pick a [project](../../README.md#projects).

Follow [setup](SETUP.md) to run the suite or one topic with Python 3.12.

## Find an example

| Topic                           | Question                                                           |
| ------------------------------- | ------------------------------------------------------------------ |
| [HTTP](clients/http/)           | When should the caller get the raw response?                       |
| [gRPC](clients/grpc/)           | Did the service report a problem or did the RPC fail?              |
| [WebSocket](clients/websocket/) | Which message should the client return first?                      |
| [Kafka](clients/kafka/)         | How do you distinguish an idle consumer from a broker error?       |
| [Builders](builders/)           | Which fields belong in the request and which belong in the event?  |
| [Schemas](schemas/)             | How do you clear a field without changing unrelated settings?      |
| [Test data](test_data/)         | Can you read a case without opening three fixtures?                |
| [Fixtures](fixtures/)           | Who cleans up a variable number of uploads?                        |
| [Assertions](assertions/)       | Will a matching quantity hide the wrong order?                     |
| [Workflows](workflows/)         | How do you pass a server-generated ID to the next operation?       |
| [Expectations](expectations/)   | How do you detect a double debit when the reservation looks right? |
| [Polling](polling/)             | Which responses justify another read?                              |
| [Mocks](mocks/)                 | How do you prove pricing was called exactly once?                  |
| [Elements](elements/)           | How do you select the second row of a particular board?            |
| [Components](components/)       | How do you delete the right task when two titles match?            |
| [Pages](pages/)                 | What belongs on the page when the form and card already exist?     |
| [Reporting](reporting/)         | What should an HTTP failure leave in the report?                   |
| [Configuration](configuration/) | Which environment variables configure a particular service?        |
| [Parallelism](parallelism/)     | How do you isolate two tests on the same worker?                   |

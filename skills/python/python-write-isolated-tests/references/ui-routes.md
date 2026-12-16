# UI route mocking

Use Playwright route interception when the scenario checks frontend behavior under a
controlled API response. Keep the page and its UI logic real. State explicitly that the
test does not verify backend persistence or the deployed service's contract.

Install routes before navigation or the action that sends the request. Match the intended
URL and method narrowly. Use payloads and error statuses supported by the API contract;
avoid a broad catch-all that silently satisfies unrelated requests. Preserve the project's
service-worker configuration and confirm that the request is actually intercepted.

Own routes through the test's page/context lifecycle and keep responses independent across
workers. Reuse existing mock helpers when they describe the same domain scenario. Include
pagination, empty states or errors only when they are relevant to the behavior under test.

Assert the UI outcome against the supplied scenario: rendered values, loading completion,
error message, absence or disabled action. When the request itself matters, verify its
method and relevant payload too. A fulfilled mock or an observed request alone does not
prove the frontend behaved correctly.

[Playwright network mocking](https://playwright.dev/python/docs/mock)

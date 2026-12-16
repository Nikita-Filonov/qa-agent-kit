# Negative API scenarios

Use the published contract to distinguish malformed input, domain validation, missing data,
authentication and authorization. Assert the documented status and meaningful error fields.
Do not accept any 4xx or 5xx as success.

A strongly validated request model may prevent constructing the invalid input being tested.
Use an existing raw-response/raw-payload client path or add a narrowly scoped method that
preserves transport configuration. Do not loosen production request models to accommodate
a negative test. Avoid raise_for_status in a path that must expose an error response.

Check status before parsing a success model. For PATCH test omitted, null and explicit
values separately where the contract distinguishes them. Keep request and response schemas
separate when their required fields differ. Pydantic coercion/defaults can hide missing or
wrongly typed response fields; use the project's explicit JSON Schema/raw checks when needed.

For forbidden mutations, assert the protected state remains unchanged when required.

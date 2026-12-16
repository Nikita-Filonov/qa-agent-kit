---
name: python-write-api-tests
description: "Write Python HTTP API tests with existing HTTPX clients, Pydantic models, pytest fixtures and domain assertions. Supports sync/async and positive/negative contracts."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: python
---

# Write Python HTTP API tests

Read the endpoint contract, a neighboring test, client builder, request/response models,
fixture modules and assertion helpers. Determine sync/async and installed versions.
Read [async execution](references/async.md) for async projects and
[negative scenarios](references/negative-scenarios.md) when testing invalid inputs or errors.

## Extend the existing layers

Keep base URL, authentication, timeout and transport hooks in the established client
configuration. Put endpoint paths, serialization and query construction in the domain
client. Reuse route enums when present. Do not add a parallel client stack to the test body.

Preserve raw-response methods for status, headers and error-body checks. Typed convenience
methods can simplify setup, but must not make negative tests impossible. Use the project's
Pydantic conventions for aliases, JSON serialization and model construction. For PATCH,
distinguish omitted values from explicit null according to the contract.

Use fixtures for prerequisite state and cleanup, with dependencies visible in signatures.
Track the input used to create data so assertions can compare against an independent
expectation. Faker may create unrelated valid values; boundary and error inputs should be
explicit. Close transport resources through their owning fixtures or context managers.

## Assert the behavior

Check the expected status before parsing a success-only model. Validate significant fields
and required side effects using domain assertions. Preserve contract/schema checks used by
the project. Do not derive a supposed strict response contract from a permissive request
model merely because the classes share fields.

For updates and deletes, verify persisted state or subsequent retrieval when the contract
requires it. Keep requests scoped to test-owned data; a global reset is not worker isolation.

## Finish

Run the focused selection and affected tests, check cleanup, and report exact results.
If the service cannot run, distinguish static validation from runtime verification. Explain
any contract question left open; never change expected values to match an unexplained response.

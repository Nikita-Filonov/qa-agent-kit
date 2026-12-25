---
rules:
  - Use module functions for stateless helpers and instances for shared dependencies.
---

# Write test code that exposes the important decisions

Use a module function for a deterministic conversion or comparison with no owned state. Use an
instance when methods share a client, page, deadline policy or a deliberate set of
dependencies. Keep state bound to a test out of class attributes and mutable defaults.

## Read the operation in order

A bounded lookup usually needs a read operation and a predicate. In
[OrderReader][orders] both capture the
same order ID. Named local functions keep the time budget and rejection behavior visible
together. Extract a module-level function when a second caller needs that exact policy. Avoid
alternating among inline lambdas, nested functions and private module functions for identical
operations.

Use keyword arguments for quantities, deadlines and actor IDs when swapping two positional
arguments would still type-check. A local name such as `original` explains why a snapshot must
survive the next action. An alias for a client already available under a clear name rarely
does.

## Review the diff

Look for three signs that a “cleanup” changed behavior. A helper now swallows an exception. A
default replaces false or zero. A comparison reads a freshly generated value instead of the
original input. Check a negative variant before accepting the simplification.

Keep decorators close to meaningful [report steps][allure]. Apply the
repository formatter and importer configuration after moving a module.

[orders]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/workflows/orders.py
[allure]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/integrations/allure.md

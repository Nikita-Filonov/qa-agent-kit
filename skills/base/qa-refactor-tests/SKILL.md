---
name: qa-refactor-tests
description: "Refactor existing automated tests while preserving their observable checks and test-level boundaries. Use for requested cleanup, extraction or migration of test infrastructure."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: base
---

# Refactor automated tests

Identify the duplication or maintenance problem and trace the affected tests through
fixtures, clients/pages and assertions. Record the current checks and baseline command.
Keep unrelated failures visible rather than fixing them opportunistically.

## Preserve the contract

Move code by responsibility: scenario, interaction, preparation, validation or reporting.
Reuse an abstraction when it represents the same behavior; similar syntax alone is not a
reason to introduce a base class or factory. Preserve raw responses needed by negative
API tests and explicit UI checks needed to diagnose failures.

Check fixture discovery, marker selection, setup/teardown, resource ownership and sync/async
boundaries. Preserve assertion strength, collected scenarios and relevant report labels.
Do not change the test level by replacing a real integration with a mock without an
explicit decision. Keep any intended behavior change separate and explained.

## Verify

Run the affected selection before and after when the environment permits. Compare collected
cases and results, including negative cases. For new shared helpers, exercise more than one
caller and a failing input. Show the simplified responsibility map and actual verification.
A shorter test is useful only if it still detects the same incorrect behavior.

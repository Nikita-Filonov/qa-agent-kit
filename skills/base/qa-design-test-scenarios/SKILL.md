---
name: qa-design-test-scenarios
description: "Turn requirements, API contracts or incidents into prioritized test scenarios with explicit data, boundaries, actions and expected effects."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: base
---

# Design test scenarios

Find one incorrect implementation that could return a plausible response. Choose the
observation that would expose it. Use the requirement or accepted contract to decide what
must happen, including what must remain unchanged.

## Choose the cases

1. Read the [design guide](standards/base/quality/design.md). Identify the actor, initial
   state and smallest boundary that still exercises the decision. Check existing scenarios
   before adding another layer of coverage.
2. Vary one cause at a time. For a permission failure, keep the resource valid and change
   the actor. For a boundary, compare both sides and the value on the boundary.
3. Choose an [independent expectation](standards/base/principles/assertions.md). In
   [Users](examples/go/projects/users/tests/users/rename_test.go), a rejected name change
   needs a read before and after the write. An error body alone cannot show preservation.
4. For delayed effects, specify when observation starts, the correlation key, the completion
   signal and a deadline. Distinguish a terminal refusal from work still in progress.

## Make each scenario implementable

For each case, give the requirement, priority and risk behind it. Name the layer, setup
owner, inputs, action, observable effects, protected state and cleanup.
Group variants with the same execution path. Check [who inherits a new data row](standards/base/quality/add-scenario.md)
against the [stock matrix](examples/python/projects/orders/testdata/products.py).

For a fixed execution budget, count each independently run data row. State the total
and list lower-priority variants separately. Grouping rows under one title still
requires a run per row.

Return the smallest set covering the distinct risks. Name any missing business decision
and the cases it blocks. Keep the supported cases actionable without guessing the answer.

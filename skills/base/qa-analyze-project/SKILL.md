---
name: qa-analyze-project
description: "Analyze an existing test repository before adding or changing tests. Identify architecture, execution boundaries, contracts, fixtures and verification commands."
license: Apache-2.0
metadata:
  author: Nikita Filonov
  language: base
---

# Analyze a test project

Read project instructions, dependency files, test configuration and CI, then follow one
representative test through its clients or pages, data preparation and assertions.
Inspect implementation and callers; a README alone is not an architecture map.

## Establish the working context

- Identify the language, runner, sync/async mode, test levels and system under test.
- Find the source of expected behavior: requirements, contracts and explicitly accepted
  decisions. Existing implementation is evidence, not automatic proof of correctness.
- Locate reusable clients, pages, components, models, assertions and fixture modules.
- Trace resource ownership: client/channel/browser creation, test data and cleanup.
- Determine which commands are local, which need services, and which write shared state.
  Read configuration keys without printing credentials or private environment files.
- Check how traces, logs and reports are captured, especially when setup or teardown fails.

## Produce an actionable map

Return a compact map of responsibilities with actual file paths, the relevant command
sequence, required services, reusable building blocks and unresolved contract questions.
Distinguish observations from proposed improvements. Explain the smallest extension point
for the requested task. Do not reorganize the repository as part of discovery.

A project is understood when another engineer can locate the right layer, prepare its
prerequisites and identify a meaningful verification command from your report.

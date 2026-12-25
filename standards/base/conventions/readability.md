---
rules:
  - Keep the inputs that explain the expected result visible in the scenario.
---

# Make the case readable without opening five files

Start with the failure message. A total of 375 cents is easy to review when the
[quote scenario][test-quote] also
shows three units and 125 cents per unit. Hiding one of the numbers behind a default forces a
reader to reconstruct a calculation before they can review it.

## What stays beside the action

Keep the requested quantity, actor switch, exceptional input and expected outcome visible.
Move incidental setup such as opening a channel, acquiring a browser context and configuring a
base URL to their owners. A named case is a useful compromise when several tests reuse the
same facts.

| Edit                         | Question for the reviewer                                              |
| ---------------------------- | ---------------------------------------------------------------------- |
| Replace a tuple with a model | Can a reader tell who sends and who receives without knowing position? |
| Inline a temporary           | Does the old name capture a snapshot or only shorten a path?           |
| Extract a helper             | Can the caller still see the operation count and target?               |
| Add a report step            | Does it identify a failing business operation or repeat the next line? |

A local `before` value matters even if referenced once. It records time. An alias for a live
mutable object provides no historical evidence. Copy the relevant fields when the underlying
client mutates its model.

## Check the trade-off

Take a successful and rejected variant. Read just their names and bodies. You should be able
to predict the difference in inputs and the first different observation. If you must open a
helper to learn which variant ran, surface that decision. Keep
[routine conversion][builders] out of the body.

[test-quote]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/checkout/tests/checkout/test_quote.py
[builders]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/concepts/builders.md

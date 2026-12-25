# How do you select the second row of a particular board?

`BaseElement` formats a test ID and applies `nth` only when supplied. A [text
element](controls.py) uses Playwright’s retrying assertion. The same locator template
works across boards.

[Implementation](base_element.py) · [Test](test_text.py) · [Full project][base-element]

Run from `examples/python/concepts` after [setup](../SETUP.md).

```bash
python -m pytest -q elements
```

**Try it.** Ignore the board ID or always take the first match. The two checks should no
longer see Review followed by Ship.

[base-element]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/elements/base_element.py

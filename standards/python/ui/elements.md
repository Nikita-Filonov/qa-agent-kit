# What makes an element wrapper useful?

An element represents one kind of interaction. A button knows how to click and check enabled
state. An input knows how to fill and verify a value. Neither needs to know what a task is.

## Bind the description, resolve the target on use

[python/projects/tasks-ui/elements/base_element.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/elements/base_element.py#L15-L19)

```python
    def get_locator(self, nth: int | None = None, **params: int) -> Locator:
        selector = self.locator.format(**params)
        logger.info("Locate %s by %s, index=%s", self.name, selector, nth)
        locator = self.page.locator(selector)
        return locator if nth is None else locator.nth(nth)
```

The page factory stores the page, selector template and readable name. The caller supplies a
concrete task ID or an intentional position. Keeping `nth=None` distinct from `nth=0`
preserves strict matching when the caller expects one control. Test the first index
explicitly. A truthiness check silently ignores zero.

[Tasks][button] centralizes consistent
action steps and checks. The
[focused element][base-element] uses test IDs
directly. Both let callers work with semantic operations while the locator can resolve against
the current DOM after a rerender.

## Decide whether to introduce a type

A new link with no behavior beyond an existing click usually needs an instance. A reusable
date picker with a header, popup and calendar grid typically needs a
[component][components]. In a small suite using native Playwright locators consistently,
adding a wrapper around one assertion can obscure the selector without buying any behavior.

Run [the two-board exercise][elements-guide] for both
indices. Then remove the explicit index on a repeated title. Check that ambiguity is visible.
See [locator selection][locators].

[button]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/elements/button.py
[base-element]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/elements/base_element.py
[components]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/ui/components.md
[elements-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/elements/README.md
[locators]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/ui/locators.md

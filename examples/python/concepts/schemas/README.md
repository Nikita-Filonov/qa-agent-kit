# How do you clear a field without changing unrelated settings?

The request uses a serialization alias and `exclude_unset=True`. The response requires
`displayName` even when its value is null. The tests cover omission, null, false, empty
text and an explicit default.

[Implementation](profile.py) · [Test](test_patch.py) · [Full project][schema]

Run from `examples/python/concepts` after [setup](../SETUP.md).

```bash
python -m pytest -q schemas
```

**Try it.** Replace `exclude_unset` with `exclude_none`. Clearing the name disappears from
the payload and a default setting leaks into the request.

[schema]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat/clients/http/users/schema.py

# Who cleans up a variable number of uploads?

The session owns an upload directory. Each test gets a factory and an `ExitStack`. Each
create registers its cleanup before writing. The test deletes one file itself,
so cleanup tolerates a missing file.

[Example and test](test_uploads.py) · [Full project][courses]

Run from `examples/python/concepts` after [setup](../SETUP.md).

```bash
python -m pytest -q fixtures
```

**Try it.** Remove the cleanup callback and run both cases on one worker. The second case
sees its predecessor’s file.

[courses]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/courses/fixtures/courses.py

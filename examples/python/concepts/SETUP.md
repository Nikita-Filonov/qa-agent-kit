# Run Python concept tests

From `examples/python/concepts`, create a local environment with Python 3.12.

```bash
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt
# Only for elements, components and pages
python -m playwright install chromium --only-shell
python -m pytest -q
```

A skill includes selected topics. Run `python -m pytest --collect-only -q` to list the
installed tests. To run one topic, use the command in that topic's README. Add `-n 2`
to run with two workers.

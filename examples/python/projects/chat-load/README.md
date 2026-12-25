# Chat · Locust

Start the [local chat server](../chat/README.md#start-the-server) on port 8100.
From this directory, run a five-second smoke test with two users. The explicit
`--host` keeps the run local even if `CHAT_HTTP_URL` points elsewhere.

```bash
uv run --no-project --isolated --python 3.12 --with-requirements requirements.txt \
  locust --host http://127.0.0.1:8100 --headless -u 2 -r 1 -t 5s \
  --only-summary --exit-code-on-error 1
```

The [load profile](locustfile.py) sets pacing. Each [reader](scenarios/read_profile.py)
registers once. The [checks](checks/users.py) validate the ID, username and creation time
inside the Locust response context so a wrong profile counts as a failed read.
Failed registration stops that user. All profile reads share one statistics row,
even though each user requests a different URL.

Check for two successful registrations and successful reads. Stop the server
after the run. This short run checks the script only.

To check [failure classification](tests/test_http.py) without a server, run

```bash
LOCUST_SKIP_MONKEY_PATCH=1 uv run --no-project --isolated --python 3.12 \
  --with-requirements requirements.txt python -m unittest discover -s tests
```

Based on [performance-tests](https://github.com/Nikita-Filonov/performance-tests).

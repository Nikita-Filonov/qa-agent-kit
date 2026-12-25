# Courses · gRPC

[Course tests](tests/courses/test_courses.py) compare stored fields with the
original creation response, check `NOT_FOUND` for a missing ID and reject an unspecified
difficulty with `INVALID_ARGUMENT`. The [fixture](fixtures/courses.py) removes the course
after the read, including when field assertions fail. The [checks](assertions/courses.py)
compare the full persisted message, including the server-assigned creation time.

## Start the server

Use the generated stubs from the same checkout for both sides of the call.

```bash
git clone https://github.com/Nikita-Filonov/grpc-api-tests.git target
git -C target switch --detach 06f8e90f4afb9102598cea7404370de9070ebd1d
cd target
env 'COURSES_GRPC_SERVER.PORT=9100' 'COURSES_GRPC_SERVER.HOST=127.0.0.1' \
  'COURSES_SQLITE_DATABASE.FILE=./courses.db' PYTHONPATH=protos/gen uv run --no-project --isolated --python 3.12 \
  --with-requirements ../server.txt python -m app.server
```

## Run the tests

Open a second terminal in this example’s directory.

```bash
COURSES_GRPC_ADDRESS=127.0.0.1:9100 PYTHONPATH=target/protos/gen \
  uv run --no-project --isolated --python 3.12 --with-requirements requirements.txt \
  python -m pytest -q
```

Stop the server with Ctrl+C. Its SQLite file stays inside `target/`.

Based on [grpc-api-tests](https://github.com/Nikita-Filonov/grpc-api-tests).

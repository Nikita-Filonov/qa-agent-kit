from dataclasses import asdict, dataclass
from http import HTTPMethod, HTTPStatus
from urllib.parse import urlsplit

from playwright.sync_api import Route
from pydantic import JsonValue

from schema.tasks import Task
from tools.routes import APIRoute


@dataclass(frozen=True)
class TaskWrite:
    method: HTTPMethod
    path: str
    body: JsonValue = None


class TasksAPI:
    def __init__(self) -> None:
        self._tasks: dict[int, Task] = {}
        self.created: Task | None = None
        self.writes: list[TaskWrite] = []

    def seed(self, tasks: list[Task]) -> None:
        self._tasks = {task.id: task for task in tasks}

    def handle(self, route: Route) -> None:
        request = route.request
        path = urlsplit(request.url).path
        method = HTTPMethod(request.method)
        if method == HTTPMethod.GET and path == APIRoute.TASKS:
            route.fulfill(json=[asdict(task) for task in self._tasks.values()])
            return

        body = request.post_data_json if request.post_data else None
        self.writes.append(TaskWrite(method=method, path=path, body=body))
        if method == HTTPMethod.POST and path == APIRoute.TASKS:
            self._create(route, body)
        elif method == HTTPMethod.DELETE and path.startswith(f"{APIRoute.TASKS}/"):
            self._delete(route, path.removeprefix(f"{APIRoute.TASKS}/"))
        else:
            route.fulfill(status=HTTPStatus.NOT_FOUND, json={"detail": "Unexpected task request"})

    def _create(self, route: Route, body: JsonValue) -> None:
        title = body.get("title") if isinstance(body, dict) else None
        if not isinstance(title, str):
            route.fulfill(
                status=HTTPStatus.UNPROCESSABLE_ENTITY, json={"detail": "Missing task title"}
            )
            return

        task = Task(id=max(self._tasks, default=0) + 1, title=title)
        self._tasks[task.id] = task
        self.created = task
        route.fulfill(status=HTTPStatus.CREATED, json=asdict(task))

    def _delete(self, route: Route, key: str) -> None:
        if not key.isdecimal() or int(key) not in self._tasks:
            route.fulfill(status=HTTPStatus.NOT_FOUND, json={"detail": "Unknown task"})
            return

        del self._tasks[int(key)]
        route.fulfill(status=HTTPStatus.NO_CONTENT)

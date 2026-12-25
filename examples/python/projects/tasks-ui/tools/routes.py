from enum import StrEnum

# The Todo script sends API calls to this origin.
ORIGIN = "http://localhost:8000"


class AppRoute(StrEnum):
    TASKS = "/"
    SCRIPT = "/app.js"


class APIRoute(StrEnum):
    TASKS = "/api/v1/tasks"

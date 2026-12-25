from dataclasses import dataclass

from schema.tasks import Task


@dataclass(frozen=True)
class DeleteTaskData:
    target: Task
    remaining: Task

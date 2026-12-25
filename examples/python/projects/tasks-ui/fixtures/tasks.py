import pytest

from schema.tasks import Task
from testdata.tasks import DeleteTaskData


@pytest.fixture
def delete_task_data() -> DeleteTaskData:
    return DeleteTaskData(
        target=Task(id=17, title="Review order"), remaining=Task(id=42, title="Ship parcel")
    )

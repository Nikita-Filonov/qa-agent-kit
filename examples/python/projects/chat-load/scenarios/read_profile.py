from locust import TaskSet, task
from locust.exception import StopUser

from checks.users import check_profile, check_registration
from clients.http.users.client import UsersClient
from clients.http.users.schema import CreateUserRequest
from config import settings


class ReadProfileTasks(TaskSet):
    def on_start(self) -> None:
        self.users = UsersClient(self.client, timeout=settings.timeout)
        request = CreateUserRequest()
        with self.users.create_user_api(request) as response:
            profile = check_registration(response, request)
        if profile is None:
            raise StopUser()
        self.profile = profile

    @task
    def read_profile(self) -> None:
        with self.users.get_user_api(self.profile.id) as response:
            check_profile(response, self.profile)

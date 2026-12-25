from locust import HttpUser, between

from config import settings
from scenarios.read_profile import ReadProfileTasks


class ChatReader(HttpUser):
    host = settings.http_url
    wait_time = between(0.3, 0.8)
    tasks = [ReadProfileTasks]

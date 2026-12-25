# Which state belongs to one virtual user?

A reader needs a registered profile before its first GET. Registering on every iteration
changes the traffic mix. Sharing the last registered profile across users hides identity bugs
and concentrates reads on a single key.

[python/projects/chat-load/scenarios/read_profile.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat-load/scenarios/read_profile.py#L10-L23)

```python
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
```

The [load profile][locustfile] assigns one
repeating TaskSet to each reader. This setup runs when the task set starts. A scenario that
exits and re-enters a task set may run its setup again. Choose the user lifecycle instead when
the account must survive several task sets.

## Decide what happens after failure

A failed registration leaves no valid target. The checker records the failure and the task set
stops that user. Continuing with a default identity would create artificial 404 traffic.
Stopping many users can also reduce achieved load. Inspect active users, successful
registrations and reads together.

An expired credential during a long-lived session may require a modeled refresh journey. Give
refresh its own request name and bound attempts. Avoid an invisible login retry around every
GET.

## Smoke check

Use the [local run][chat-load-guide]. Confirm distinct
identities with controlled server records and one statistics row for profile reads. Force one
failed registration. Verify that account generates no reads. Check the changed population
before interpreting [throughput][workload].

[locustfile]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat-load/locustfile.py
[chat-load-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/chat-load/README.md
[workload]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/load/workload.md

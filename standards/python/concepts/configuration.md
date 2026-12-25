# Which settings should be shared?

Put environmental facts in typed settings and scenario facts in test data. Changing a service
address should not change the selected stock level. A timeout should carry a unit wherever a
caller could reasonably guess wrong.

[python/projects/orders/config.py](https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/config.py#L5-L14)

```python
class TestSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    orders_base_url: str = "http://127.0.0.1:8011"
    warehouse_base_url: str = "http://127.0.0.1:8012"
    kafka_bootstrap_servers: str = "127.0.0.1:19092"
    warehouse_group_id: str = "warehouse"
    request_timeout_seconds: PositiveFloat = 5
    wait_timeout_seconds: PositiveFloat = 10
    poll_interval_seconds: PositiveFloat = 0.1
```

The API and polling settings use seconds. The
[producer fixture][kafka] converts to
milliseconds for the client. The
[browser][config] accepts milliseconds directly.
Centralize conversions at the adapter and check the smallest permitted value. A positive
fractional second truncated to zero milliseconds can change the library’s timeout policy.

## Make overrides reproducible

Use a project-specific prefix where environments overlap. The
[settings exercise][configuration-guide] changes a
prefixed URL and sets an unrelated timeout. Only the prefixed settings should affect the
result. Construct the settings after overrides. Monkeypatching an environment variable after a
module-level instance exists cannot retroactively change that object.

In Orders, `settings = TestSettings()` runs during import. A zero `wait_timeout_seconds` can
stop collection before pytest has a test to report. Build a fresh settings object in a unit
test and check that the validation error identifies the field. For credentials used by only
one service,
[validate when its fixture starts][dependencies].
Keep secret values out of the error message.

[kafka]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/orders/fixtures/kafka.py
[config]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/projects/tasks-ui/config.py
[configuration-guide]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/examples/python/concepts/configuration/README.md
[dependencies]: https://github.com/Nikita-Filonov/qa-agent-kit/blob/main/standards/python/architecture/dependencies.md#register-without-opening

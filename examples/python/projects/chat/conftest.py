import pytest

pytest.register_assert_rewrite("assertions")

pytest_plugins = (
    "fixtures.users",
    "fixtures.chat",
)

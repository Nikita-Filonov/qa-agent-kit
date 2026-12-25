import pytest

pytest.register_assert_rewrite("assertions")
pytest_plugins = ("fixtures.browser", "fixtures.tasks", "fixtures.mocks", "fixtures.pages")

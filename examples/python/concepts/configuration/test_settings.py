import pytest
from pydantic import HttpUrl, PositiveFloat, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict


class OrdersSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="ORDERS_")
    url: HttpUrl = HttpUrl("http://127.0.0.1:8011")
    timeout: PositiveFloat = 2


def test_only_service_variables_override_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ORDERS_URL", "http://127.0.0.1:8080")
    monkeypatch.setenv("TIMEOUT", "30")
    monkeypatch.delenv("ORDERS_TIMEOUT", raising=False)

    settings = OrdersSettings()

    assert settings.url.port == 8080
    assert settings.timeout == 2


def test_invalid_timeout_fails_before_connecting(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ORDERS_URL", "https://orders.example")
    monkeypatch.setenv("ORDERS_TIMEOUT", "0")

    with pytest.raises(ValidationError, match="timeout"):
        OrdersSettings()

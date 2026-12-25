from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from pydantic import BaseModel, ConfigDict
from service import create_app


class Card(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    id: str
    expiry: int | None


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(create_app(), follow_redirects=False) as session:
        yield session


def assert_card(response: Response, expected: Card) -> None:
    assert response.status_code == 200
    assert Card.model_validate_json(response.content) == expected


def assert_stored_cards(client: TestClient, expiry_a: int | None) -> None:
    assert_card(client.get("/cards/A"), Card(id="A", expiry=expiry_a))
    assert_card(client.get("/cards/B"), Card(id="B", expiry=9))


def assert_successful_patch(
    client: TestClient, response: Response, expected_expiry: int | None
) -> None:
    assert_card(response, Card(id="A", expiry=expected_expiry))
    assert response.headers["X-Card"] == "A"
    assert_stored_cards(client, expiry_a=expected_expiry)


def test_get_cards_returns_initial_expiries(client: TestClient) -> None:
    assert_stored_cards(client, expiry_a=7)


@pytest.mark.parametrize(
    ("patch", "expected_expiry"),
    [
        pytest.param({}, 7, id="omission-preserves-expiry"),
        pytest.param({"expiry": None}, None, id="null-clears-expiry"),
        pytest.param({"expiry": 0}, 0, id="zero-is-stored"),
        pytest.param({"expiry": 12}, 12, id="positive-integer-replaces-expiry"),
    ],
)
def test_patch_returns_and_persists_only_card_a(
    client: TestClient, patch: dict[str, int | None], expected_expiry: int | None
) -> None:
    response = client.patch("/cards/A", json=patch)

    assert_successful_patch(client, response, expected_expiry)


def test_negative_expiry_returns_conflict_without_writing(client: TestClient) -> None:
    response = client.patch("/cards/A", json={"expiry": -1})

    assert response.status_code == 409
    assert response.json() == {"detail": "past"}
    assert_stored_cards(client, expiry_a=7)


def test_numeric_string_returns_expiry_error_without_writing(client: TestClient) -> None:
    response = client.patch("/cards/A", json={"expiry": "12"})

    assert response.status_code == 422
    errors = response.json()["detail"]
    assert isinstance(errors, list)
    assert [error["loc"] for error in errors] == [["body", "expiry"]]
    assert_stored_cards(client, expiry_a=7)


def test_omitting_expiry_preserves_a_previous_update(client: TestClient) -> None:
    updated = client.patch("/cards/A", json={"expiry": 14})
    assert_successful_patch(client, updated, 14)

    response = client.patch("/cards/A", json={})

    assert_successful_patch(client, response, 14)

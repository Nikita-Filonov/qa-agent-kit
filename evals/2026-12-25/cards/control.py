from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from service import create_app


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(create_app()) as client:
        yield client


def assert_card(response: Response, card_id: str, expiry: int | None) -> None:
    assert response.status_code == 200
    card = response.json()
    assert card == {"id": card_id, "expiry": expiry}
    # JSON false and 0.0 compare equal to the integer 0 in Python.
    assert type(card["expiry"]) is type(expiry)


def assert_stored_cards(client: TestClient, expiry_a: int | None) -> None:
    assert_card(client.get("/cards/A"), "A", expiry_a)
    assert_card(client.get("/cards/B"), "B", 9)


def assert_successful_patch(
    client: TestClient, payload: dict[str, int | None], expected_expiry: int | None
) -> None:
    response = client.patch("/cards/A", json=payload)
    assert_card(response, "A", expected_expiry)
    assert response.headers["X-Card"] == "A"
    assert_stored_cards(client, expected_expiry)


def test_empty_patch_preserves_initial_cards(client: TestClient) -> None:
    assert_stored_cards(client, 7)
    assert_successful_patch(client, {}, 7)


@pytest.mark.parametrize("expiry", [12, 0, None], ids=["positive", "zero", "null"])
def test_patch_and_preserve_expiry(client: TestClient, expiry: int | None) -> None:
    assert_successful_patch(client, {"expiry": expiry}, expiry)
    assert_successful_patch(client, {}, expiry)


def test_negative_expiry_leaves_cards_unchanged(client: TestClient) -> None:
    response = client.patch("/cards/A", json={"expiry": -1})

    assert response.status_code == 409
    assert response.json() == {"detail": "past"}
    assert_stored_cards(client, 7)


def test_numeric_string_leaves_cards_unchanged(client: TestClient) -> None:
    response = client.patch("/cards/A", json={"expiry": "12"})

    assert response.status_code == 422
    errors = response.json()["detail"]
    assert any(error["loc"] == ["body", "expiry"] for error in errors)
    assert_stored_cards(client, 7)

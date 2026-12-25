from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from service import create_app

SAVED_EXPIRY = 14


def assert_card(response: Response, card_id: str, expiry: int | None) -> None:
    assert response.status_code == 200
    card = response.json()
    assert card == {"id": card_id, "expiry": expiry}
    # JSON false and 0.0 compare equal to the integer zero in Python.
    assert type(card["expiry"]) is type(expiry)


def assert_stored_cards(client: TestClient, expiry_a: int | None) -> None:
    assert_card(client.get("/cards/A"), "A", expiry_a)
    assert_card(client.get("/cards/B"), "B", 9)


def assert_updated_card(response: Response, expiry: int | None) -> None:
    assert_card(response, "A", expiry)
    assert response.headers.get("X-Card") == "A"


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(create_app()) as client:
        yield client


@pytest.fixture
def saved_cards(client: TestClient) -> TestClient:
    # A reset to the initial expiry must be distinguishable from preservation.
    response = client.patch("/cards/A", json={"expiry": SAVED_EXPIRY})
    assert_updated_card(response, SAVED_EXPIRY)
    assert_stored_cards(client, SAVED_EXPIRY)
    return client


def test_get_cards_returns_initial_expiries(client: TestClient) -> None:
    assert_stored_cards(client, 7)


@pytest.mark.parametrize(
    ("payload", "expected_expiry"),
    [
        pytest.param({}, SAVED_EXPIRY, id="omission-preserves-saved-expiry"),
        pytest.param({"expiry": None}, None, id="null-clears-expiry"),
        pytest.param({"expiry": 0}, 0, id="zero-sets-expiry"),
    ],
)
def test_patch_returns_and_persists_only_card_a(
    saved_cards: TestClient, payload: dict[str, int | None], expected_expiry: int | None
) -> None:
    response = saved_cards.patch("/cards/A", json=payload)

    assert_updated_card(response, expected_expiry)
    assert_stored_cards(saved_cards, expected_expiry)


def test_negative_expiry_returns_conflict_without_writing(saved_cards: TestClient) -> None:
    response = saved_cards.patch("/cards/A", json={"expiry": -1})

    assert response.status_code == 409
    assert response.json() == {"detail": "past"}
    assert_stored_cards(saved_cards, SAVED_EXPIRY)


def test_numeric_string_is_rejected_for_expiry_without_writing(
    saved_cards: TestClient,
) -> None:
    response = saved_cards.patch("/cards/A", json={"expiry": "12"})

    assert response.status_code == 422
    errors = response.json()["detail"]
    assert isinstance(errors, list)
    assert any(error.get("loc") == ["body", "expiry"] for error in errors), errors
    assert_stored_cards(saved_cards, SAVED_EXPIRY)

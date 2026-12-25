import re

import allure

from assertions.base import assert_equal
from clients.http.messages.schema import Message
from clients.http.users.schema import User
from clients.ws.chat.schema import EventType, IncomingEvent, OutgoingEvent


@allure.step("Check the initial chat history")
def assert_history(actual: OutgoingEvent, expected: list[Message]) -> None:
    history = [message.model_dump() for message in expected]
    assert_equal(
        actual.model_dump(exclude_none=True),
        {"type": EventType.HISTORY, "history": history},
        "history event",
    )


@allure.step("Check who joined the room")
def assert_joined(actual: OutgoingEvent, peer: User) -> None:
    assert_equal(
        actual.model_dump(exclude_none=True),
        {"type": EventType.JOINED, "user": peer.model_dump()},
        "join event",
    )


@allure.step("Check that message text is too short")
def assert_empty_message_error(actual: OutgoingEvent) -> None:
    assert_equal(
        actual.model_dump(exclude={"detail"}, exclude_none=True),
        {"type": EventType.ERROR},
        "error event",
    )
    # The server sends the rendered validation error, including the field and rule.
    assert re.search(
        r"^text\n[ \t]+[^\n]*\[type=string_too_short[,\]]", actual.detail or "", re.MULTILINE
    ), f"Expected string_too_short for text, got {actual.detail!r}"


@allure.step("Check delivered message and sender")
def assert_delivered(actual: OutgoingEvent, author: User, sent: IncomingEvent) -> None:
    assert actual.message is not None, f"Expected a message, got {actual.type}"
    expected = Message(
        id=actual.message.id,
        created_at=actual.message.created_at,
        user_id=author.id,
        username=author.username,
        text=sent.text,
    )
    assert_equal(
        actual.model_dump(exclude_none=True),
        {"type": EventType.MESSAGE, "message": expected.model_dump()},
        "message event",
    )


@allure.step("Check both peers saw the same event")
def assert_echo(echo: OutgoingEvent, received: OutgoingEvent) -> None:
    assert_equal(echo, received, "sender echo")

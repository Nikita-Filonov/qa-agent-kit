import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import allure
from websockets.asyncio.client import ClientConnection, connect

from config import settings
from tools.logger import get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def open_socket(route: str) -> AsyncIterator[ClientConnection]:
    logger.info("Connect to %s", route)
    async with connect(
        settings.ws_url.rstrip("/") + route,
        open_timeout=settings.timeout,
        close_timeout=settings.timeout,
    ) as socket:
        yield socket


class BaseWSClient:
    def __init__(self, client: ClientConnection) -> None:
        self._client = client

    async def send(self, data: str) -> None:
        with allure.step("Send WebSocket message"):
            allure.attach(data, name="Sent", attachment_type=allure.attachment_type.JSON)
            async with asyncio.timeout(settings.timeout):
                await self._client.send(data)

    async def receive(self) -> str | bytes:
        with allure.step("Receive WebSocket message"):
            async with asyncio.timeout(settings.timeout):
                data = await self._client.recv()
            allure.attach(data, name="Received", attachment_type=allure.attachment_type.JSON)
            return data

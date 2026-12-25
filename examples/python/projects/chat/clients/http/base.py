import allure
from httpx import AsyncClient, Response
from pydantic import BaseModel

from config import settings
from tools.logger import get_logger

logger = get_logger(__name__)


async def _report(response: Response) -> None:
    await response.aread()
    request = response.request
    logger.info("%s %s -> %s", request.method, request.url.path, response.status_code)
    allure.attach(
        response.content,
        name=f"{response.status_code} {request.url.path}",
        attachment_type=allure.attachment_type.JSON,
    )


def build_http_client() -> AsyncClient:
    return AsyncClient(
        base_url=settings.http_url,
        timeout=settings.timeout,
        trust_env=False,
        event_hooks={"response": [_report]},
    )


class BaseHTTPClient:
    def __init__(self, client: AsyncClient) -> None:
        self._client = client

    async def get(self, path: str) -> Response:
        with allure.step(f"GET {path}"):
            return await self._client.get(path)

    async def post(self, path: str, request: BaseModel) -> Response:
        with allure.step(f"POST {path}"):
            return await self._client.post(path, json=request.model_dump(mode="json"))

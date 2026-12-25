import allure
from httpx import AsyncClient, Response
from pydantic import BaseModel

from tools.logger import get_logger

logger = get_logger(__name__)


class BaseHTTPClient:
    def __init__(self, client: AsyncClient) -> None:
        self._client = client

    async def post(self, path: str, request: BaseModel) -> Response:
        with allure.step(f"POST {path}"):
            response = await self._client.post(path, json=request.model_dump(mode="json"))
            logger.info("POST %s -> %s", path, response.status_code)
            allure.attach(
                response.content, name="Response", attachment_type=allure.attachment_type.JSON
            )
            return response

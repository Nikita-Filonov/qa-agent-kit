from locust.clients import HttpSession, ResponseContextManager


class HTTPClient:
    def __init__(self, client: HttpSession, timeout: float) -> None:
        self._client = client
        self._timeout = timeout

    def request(
        self, method: str, path: str, *, route: str, body: dict[str, object] | None = None
    ) -> ResponseContextManager:
        return self._client.request(
            method, path, json=body, name=route, catch_response=True, timeout=self._timeout
        )

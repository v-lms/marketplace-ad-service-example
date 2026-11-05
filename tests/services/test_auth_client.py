import httpx
import pytest

from src.infrastructure.http.auth_client import AuthServiceUserProfileService
from src.trace_context import set_trace_id, trace_id_var


@pytest.mark.asyncio
async def test_auth_client_forwards_trace_id() -> None:
    received_headers: httpx.Headers | None = None

    async def handler(request: httpx.Request) -> httpx.Response:
        nonlocal received_headers
        received_headers = request.headers
        return httpx.Response(200, json={"user_id": 4, "name": "Alice"})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        service = AuthServiceUserProfileService(client, "http://auth/")
        token = set_trace_id("trace-auth")
        try:
            user = await service.user(4)
        finally:
            trace_id_var.reset(token)

    assert user is not None
    assert received_headers is not None
    assert received_headers["X-Trace-Id"] == "trace-auth"

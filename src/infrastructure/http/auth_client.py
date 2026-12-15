import logging
import urllib.parse

import httpx

from src.application.exceptions import AuthServiceUnavailableError
from src.application.ports.user_profile import UserInfo, UserProfileService
from src.trace_context import TRACE_ID_HEADER, get_trace_id

logger = logging.getLogger(__name__)


class AuthServiceUserProfileService(UserProfileService):
    def __init__(self, client: httpx.AsyncClient, base_url: str) -> None:
        self._client = client
        self._base_url = base_url

    async def user(self, user_id: int) -> UserInfo | None:
        url = urllib.parse.urljoin(self._base_url, f"internal/users/{user_id}")
        try:
            trace_id = get_trace_id()
            headers = {TRACE_ID_HEADER.decode(): trace_id} if trace_id else None
            resp = await self._client.get(url, headers=headers)
        except httpx.HTTPError as exc:
            logger.warning("failed to fetch user %s: %s", user_id, exc)
            return None
        if resp.status_code != 200:
            return None
        data = resp.json()
        return UserInfo(id=data["user_id"], name=data["name"])

    async def is_active(self, user_id: int) -> bool:
        url = urllib.parse.urljoin(self._base_url, f"internal/users/{user_id}")
        try:
            trace_id = get_trace_id()
            headers = {TRACE_ID_HEADER.decode(): trace_id} if trace_id else None
            resp = await self._client.get(url, headers=headers)
        except httpx.HTTPError as exc:
            logger.warning("failed to check user status %s: %s", user_id, exc)
            raise AuthServiceUnavailableError from exc
        if resp.status_code == 404:
            return False
        if resp.status_code != 200:
            raise AuthServiceUnavailableError
        try:
            data = resp.json()
        except ValueError as exc:
            raise AuthServiceUnavailableError from exc
        return data.get("status") == "active"

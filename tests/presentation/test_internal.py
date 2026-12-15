from httpx import AsyncClient


async def _create_ad(client: AsyncClient, auth_headers: dict[str, str]) -> dict:
    resp = await client.post(
        "/ads",
        headers=auth_headers,
        json={
            "title": "T",
            "description": "d",
            "price": 100,
            "category": "c",
            "city": "x",
        },
    )
    assert resp.status_code == 201
    return resp.json()


async def test_internal_get_returns_active(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    created = await _create_ad(client, auth_headers)

    resp = await client.get(f"/internal/ads/{created['id']}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == created["id"]
    assert data["status"] == "active"


async def test_internal_get_returns_archived(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    created = await _create_ad(client, auth_headers)

    del_resp = await client.delete(f"/ads/{created['id']}", headers=auth_headers)
    assert del_resp.status_code == 204

    resp = await client.get(f"/internal/ads/{created['id']}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == created["id"]
    assert data["status"] == "archived"


async def test_internal_get_not_found(client: AsyncClient) -> None:
    resp = await client.get("/internal/ads/999")
    assert resp.status_code == 404


async def test_internal_get_requires_no_auth(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    created = await _create_ad(client, auth_headers)

    resp = await client.get(f"/internal/ads/{created['id']}")
    assert resp.status_code == 200


async def test_internal_block_ad_returns_reason_in_my_ads(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    created = await _create_ad(client, auth_headers)
    resp = await client.post(
        f"/internal/ads/{created['id']}/block",
        json={
            "reason": "Объявление заблокировано: обнаружены признаки мошенничества.",
            "expected_updated_at": created["updated_at"],
        },
    )
    assert resp.status_code == 200
    assert resp.json()["applied"] is True

    mine = await client.get("/ads/my", headers=auth_headers)
    assert mine.status_code == 200
    assert mine.json()["items"][0]["status"] == "blocked"
    assert mine.json()["items"][0]["reason"]

    public = await client.get("/ads")
    assert public.json()["total"] == 0
    public_item = await client.get(f"/ads/{created['id']}")
    assert public_item.status_code == 404


async def test_internal_block_ignores_stale_snapshot(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    created = await _create_ad(client, auth_headers)
    await client.put(
        f"/ads/{created['id']}",
        headers=auth_headers,
        json={"title": "Updated"},
    )

    resp = await client.post(
        f"/internal/ads/{created['id']}/block",
        json={
            "reason": "Reason",
            "expected_updated_at": created["updated_at"],
        },
    )
    assert resp.status_code == 200
    assert resp.json()["applied"] is False


async def test_internal_archive_user_ads(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    created = await _create_ad(client, auth_headers)
    resp = await client.post("/internal/users/1/ads/archive")
    assert resp.status_code == 200
    assert resp.json()["archived_count"] == 1

    internal = await client.get(f"/internal/ads/{created['id']}")
    assert internal.json()["status"] == "archived"

    search = await client.get("/ads")
    assert search.json()["total"] == 0

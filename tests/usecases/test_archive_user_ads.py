import pytest

from src.application.usecases.archive_user_ads import ArchiveUserAds
from src.application.usecases.block_ad import BlockAd
from src.application.usecases.create_ad import CreateAd
from src.domain.entities import AdStatus
from tests.conftest import FakeUnitOfWork


@pytest.mark.asyncio
async def test_archive_user_ads_emits_remove_events_and_keeps_other_users(
    fake_uow: FakeUnitOfWork,
) -> None:
    create = CreateAd(fake_uow)
    first = await create.execute(1, "First", "d", 10, "c", "x")
    second = await create.execute(1, "Second", "d", 20, "c", "x")
    other = await create.execute(2, "Other", "d", 30, "c", "x")
    await BlockAd(fake_uow).execute(
        ad_id=second.id,
        reason="Blocked reason",
        expected_updated_at=second.updated_at,
    )

    count = await ArchiveUserAds(fake_uow).execute(1)

    assert count == 1
    assert (await fake_uow.ads.get_by_id(first.id)).status == AdStatus.ARCHIVED
    assert (await fake_uow.ads.get_by_id(second.id)).status == AdStatus.BLOCKED
    assert (await fake_uow.ads.get_by_id(other.id)).status == AdStatus.ACTIVE
    assert fake_uow.outbox.messages[-1].event_type == "ad.deleted"


@pytest.mark.asyncio
async def test_archive_user_ads_is_idempotent(fake_uow: FakeUnitOfWork) -> None:
    first = await CreateAd(fake_uow).execute(1, "First", "d", 10, "c", "x")
    usecase = ArchiveUserAds(fake_uow)

    assert await usecase.execute(1) == 1
    assert await usecase.execute(1) == 0
    assert (await fake_uow.ads.get_by_id(first.id)).status == AdStatus.ARCHIVED

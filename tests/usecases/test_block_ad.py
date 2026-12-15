import pytest

from src.application.exceptions import AdNotFoundError
from src.application.usecases.block_ad import BlockAd
from src.application.usecases.create_ad import CreateAd
from src.application.usecases.update_ad import UpdateAd
from src.domain.entities import AdStatus
from tests.conftest import FakeUnitOfWork


@pytest.mark.asyncio
async def test_block_ad_persists_reason_and_emits_update(
    fake_uow: FakeUnitOfWork,
) -> None:
    ad = await CreateAd(fake_uow).execute(
        user_id=1,
        title="Title",
        description="Description",
        price=100,
        category="Category",
        city="City",
    )

    applied = await BlockAd(fake_uow).execute(
        ad_id=ad.id,
        reason="Объявление заблокировано: обнаружены признаки мошенничества.",
        expected_updated_at=ad.updated_at,
    )

    blocked = await fake_uow.ads.get_by_id(ad.id)
    assert applied
    assert blocked is not None
    assert blocked.status == AdStatus.BLOCKED
    assert blocked.reason
    assert fake_uow.outbox.messages[-1].event_type == "ad.updated"


@pytest.mark.asyncio
async def test_block_ad_ignores_stale_snapshot(fake_uow: FakeUnitOfWork) -> None:
    ad = await CreateAd(fake_uow).execute(
        user_id=1,
        title="Title",
        description="Description",
        price=100,
        category="Category",
        city="City",
    )
    original_updated_at = ad.updated_at
    await UpdateAd(fake_uow).execute(
        ad_id=ad.id,
        user_id=1,
        title="Changed",
        description=None,
        price=None,
        category=None,
        city=None,
    )
    event_count = len(fake_uow.outbox.messages)

    applied = await BlockAd(fake_uow).execute(
        ad_id=ad.id,
        reason="Reason",
        expected_updated_at=original_updated_at,
    )

    current = await fake_uow.ads.get_by_id(ad.id)
    assert not applied
    assert current is not None and current.status == AdStatus.ACTIVE
    assert len(fake_uow.outbox.messages) == event_count


@pytest.mark.asyncio
async def test_blocked_ad_cannot_be_edited(fake_uow: FakeUnitOfWork) -> None:
    ad = await CreateAd(fake_uow).execute(
        user_id=1,
        title="Title",
        description="Description",
        price=100,
        category="Category",
        city="City",
    )
    await BlockAd(fake_uow).execute(
        ad_id=ad.id,
        reason="Reason",
        expected_updated_at=ad.updated_at,
    )

    with pytest.raises(AdNotFoundError):
        await UpdateAd(fake_uow).execute(
            ad_id=ad.id,
            user_id=1,
            title="Replacement",
            description=None,
            price=None,
            category=None,
            city=None,
        )

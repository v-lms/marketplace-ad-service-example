from datetime import datetime

from src.application.ports.uow import UnitOfWork
from src.application.ports.usecases import BlockAdPort
from src.domain.entities import AdStatus


class BlockAd(BlockAdPort):
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def execute(
        self,
        ad_id: int,
        reason: str,
        expected_updated_at: datetime,
    ) -> bool:
        async with self._uow as uow:
            ad = await uow.ads.get_by_id(ad_id)
            if (
                ad is None
                or ad.status != AdStatus.ACTIVE
                or ad.updated_at != expected_updated_at
            ):
                return False
            ad.block(reason)
            await uow.ads.save(ad)
            await uow.outbox.add("ad.updated", {"ad_id": ad.id})
            await uow.commit()
        return True

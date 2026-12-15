from src.application.ports.uow import UnitOfWork
from src.application.ports.usecases import ArchiveUserAdsPort


class ArchiveUserAds(ArchiveUserAdsPort):
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def execute(self, user_id: int) -> int:
        async with self._uow as uow:
            ads = await uow.ads.active_for_user(user_id)
            for ad in ads:
                ad.archive()
                await uow.ads.save(ad)
                await uow.outbox.add("ad.deleted", {"ad_id": ad.id})
            await uow.commit()
        return len(ads)

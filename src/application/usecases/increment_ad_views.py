from src.application.exceptions import AdNotFoundError
from src.application.ports.uow import UnitOfWork
from src.application.ports.usecases import IncrementAdViewsPort
from src.domain.entities import Ad


class IncrementAdViews(IncrementAdViewsPort):
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def execute(self, ad_id: int) -> Ad:
        async with self._uow as uow:
            ad = await uow.ads.increment_views(ad_id)
            if ad is None:
                raise AdNotFoundError
            await uow.commit()
        return ad

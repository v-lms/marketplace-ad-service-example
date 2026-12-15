from fastapi import APIRouter, HTTPException, status

from src.application.exceptions import AdNotFoundError
from src.presentation.api.dependencies import (
    ArchiveUserAdsDep,
    BlockAdDep,
    GetAdInternalDep,
)
from src.presentation.api.schemas import (
    AdResponse,
    ArchiveUserAdsResponse,
    BlockAdRequest,
    BlockAdResponse,
)

router = APIRouter(prefix="/internal", tags=["internal"])


@router.get("/ads/{ad_id}")
async def get_ad_internal(
    ad_id: int,
    usecase: GetAdInternalDep,
) -> AdResponse:
    try:
        ad = await usecase.execute(ad_id)
    except AdNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ad not found",
        )
    return AdResponse.from_entity(ad)


@router.post("/ads/{ad_id}/block")
async def block_ad_internal(
    ad_id: int,
    body: BlockAdRequest,
    usecase: BlockAdDep,
) -> BlockAdResponse:
    applied = await usecase.execute(
        ad_id=ad_id,
        reason=body.reason,
        expected_updated_at=body.expected_updated_at,
    )
    return BlockAdResponse(applied=applied)


@router.post("/users/{user_id}/ads/archive")
async def archive_user_ads_internal(
    user_id: int,
    usecase: ArchiveUserAdsDep,
) -> ArchiveUserAdsResponse:
    archived_count = await usecase.execute(user_id)
    return ArchiveUserAdsResponse(archived_count=archived_count)

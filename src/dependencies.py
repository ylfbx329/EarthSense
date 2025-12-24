from sqlalchemy.ext.asyncio import AsyncSession

from src.models import session_factory


async def get_db() -> AsyncSession:
    async with session_factory() as db:
        yield db

# def _get_model(satellite: SatelliteName) -> Type[LandsatImage] | Type[ModisImage]:
#     if satellite == "landsat":
#         return LandsatImage
#     if satellite == "modis":
#         return ModisImage
#     raise HTTPException(status_code=400, detail=f"Unknown satellite: {satellite}")

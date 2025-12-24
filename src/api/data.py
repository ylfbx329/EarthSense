# 获取类型列表
# 请求参数：无
# 响应参数：类型列表（id name）
# 获取图片列表
# 请求参数：类型、产品ID
# 响应参数：图像列表（id product_id quicklook(url) satellite_type）

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, Response
from fastapi_pagination import Page
from fastapi_pagination.ext.sqlalchemy import paginate
from sqlalchemy import select, create_engine
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import sessionmaker, selectinload

from src.dependencies import get_db
from src.models import url
from src.models.image import SatelliteType, SatelliteImage
from src.schemas.image import ImageReq, SatelliteTypeResp, ImageResp

image_router = APIRouter(
    prefix="/api/images",  # 统一前缀
    tags=["images"],  # 文档里的分组
)

SatelliteName = Literal["landsat", "modis"]  # 你后面加 sentinel-2 再扩展


@image_router.get("/types", response_model=list[SatelliteTypeResp])
async def get_satellite_types(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(SatelliteType))
    return result.scalars().all()


@image_router.get("/{id}/quicklook")
async def get_quicklook(id: int, db: AsyncSession = Depends(get_db)):
    # 强制加载 quicklook 列：
    # 如果你的模型里 quicklook 用 deferred()，必须 undefer
    stmt = (
        select(SatelliteImage.quicklook)
        .where(SatelliteImage.id == id)
    )
    obj = (await db.execute(stmt)).scalar_one_or_none()
    return Response(content=obj, media_type="image/png")


@image_router.post("", response_model=Page[ImageResp])
async def get_images(q: ImageReq, db: AsyncSession = Depends(get_db)):
    stmt = (
        select(SatelliteImage)
        .options(selectinload(SatelliteImage.satellite_type))
    )
    if q.satellite_type:
        if len(q.satellite_type) > 1 or "" not in q.satellite_type:
            stmt = (
                stmt.join(SatelliteImage.satellite_type)
                .where(SatelliteType.name.in_(q.satellite_type))
            )
    if q.product_id:
        stmt = stmt.where(SatelliteImage.product_id.ilike(f"%{q.product_id}%"))
    return await paginate(db, stmt)


if __name__ == '__main__':
    q = ImageReq(
        product_id="",
        satellite_type=[""],
    )
    engine = create_engine(
        str(url),
    )
    session_factory = sessionmaker(
        bind=engine,
        expire_on_commit=False
    )
    db = session_factory()

    stmt = select(SatelliteImage)
    if q.satellite_type:
        stmt = stmt.join(SatelliteImage.satellite_type).where(SatelliteType.name == q.satellite_type)
    if q.product_id:
        stmt = stmt.where(SatelliteImage.product_id.ilike(f"%{q.product_id}%"))
    result = db.execute(stmt)
    objs = result.scalars().all()

    pass

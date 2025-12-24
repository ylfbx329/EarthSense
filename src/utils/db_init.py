from __future__ import annotations

import logging
from pathlib import Path

from sqlalchemy import select, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import Config
from src.models import Base, engine, session_factory
from src.models.image import SatelliteType, SatelliteImage
from src.utils.data_io import read_landsat, read_modis
from src.utils.utils import logging_init


async def init_satellite_type():
    async with session_factory() as db:  # type: AsyncSession
        # 卫星类型
        satellite_type = Config.args.data.satellite_type

        stmt = (
            insert(SatelliteType)
            # 一次性插入所有
            .values([{"name": n} for n in satellite_type])
            # 唯一冲突自动撤销
            .on_conflict_do_nothing(index_elements=[SatelliteType.name])
        )

        await db.execute(stmt)
        await db.commit()


async def init_image():
    landsat_dir = Path(Config.args.data.landsat)
    modis_dir = Path(Config.args.data.modis)
    sentinel2_dir = Path(Config.args.data.sentinel_2)

    async with session_factory() as db:  # type: AsyncSession
        result = await db.execute(select(SatelliteImage.product_id))
        product_ids = result.scalars().all()
        result = await db.execute(select(SatelliteType))
        satellite_types = result.scalars().all()
        satellite_types = {t.name: t.id for t in satellite_types}

        for p in landsat_dir.iterdir():
            if p.stem in product_ids:
                logging.info(f"Landsat product {p.stem} has existed, skip!")
                continue
            data = read_landsat(p)
            stmt = (
                insert(SatelliteImage)
                .values({
                    "product_id": data["product_id"],
                    "true_color_index": [4, 3, 2],
                    "satellite_type_id": satellite_types["landsat"],
                    "quicklook": data["quicklook"],
                })
                .on_conflict_do_nothing(index_elements=[SatelliteImage.product_id])
                .returning(SatelliteImage.id)
            )
            result = await db.execute(stmt)
            result_id = result.scalar_one_or_none()
            if result_id is not None:
                logging.info(f"Landsat product {p.stem} inserted")
            else:
                logging.info(f"Landsat product {p.stem} has existed, skip!")
            await db.commit()

        for p in modis_dir.iterdir():
            if p.stem in product_ids:
                logging.info(f"MODIS product {p.stem} has existed, skip!")
                continue
            data = read_modis(p)
            stmt = (
                insert(SatelliteImage)
                .values({
                    "product_id": data["product_id"],
                    "true_color_index": [1, 4, 3],
                    "satellite_type_id": satellite_types["modis"],
                    "quicklook": data["quicklook"],
                    # "arr_250m": data["arr_250m"],
                    # "arr_250m_uncert": data["arr_250m_uncert"],
                    # "arr_500m": data["arr_500m"],
                    # "arr_500m_uncert": data["arr_500m_uncert"],
                    # "arr_1000m": data["arr_1000m"],
                    # "arr_1000m_uncert": data["arr_1000m_uncert"],
                    # "arr_1000m_emi": data["arr_1000m_emi"],
                    # "arr_1000m_emi_uncert": data["arr_1000m_emi_uncert"]
                })
                .on_conflict_do_nothing(index_elements=[SatelliteImage.product_id])
                .returning(SatelliteImage.id)
            )
            result = await db.execute(stmt)
            result_id = result.scalar_one_or_none()
            if result_id is not None:
                logging.info(f"MODIS product {p.stem} inserted")
            else:
                logging.info(f"MODIS product {p.stem} has existed, skip!")
            await db.commit()


async def init_database(reset: bool = False) -> None:
    """
    rebuild_schema=True  -> drop_all + create_all + 填充
    rebuild_schema=False -> 只清数据 + 填充
    """
    if reset:
        async with engine.begin() as conn:
            await conn.execute(text("DROP SCHEMA IF EXISTS public CASCADE"))
            await conn.execute(text("CREATE SCHEMA public"))
            await conn.run_sync(Base.metadata.create_all)

    await init_satellite_type()
    await init_image()


if __name__ == '__main__':
    import asyncio

    cfg_path = Path("E:\program\EarthSense\config\config.yaml")
    Config.read_cfg(cfg_path)
    logging_init()
    asyncio.run(init_database())

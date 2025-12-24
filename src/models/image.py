from __future__ import annotations

import io
from typing import List, Optional

import numpy as np
from sqlalchemy import String, LargeBinary, ForeignKey, ARRAY, Integer, TypeDecorator
from sqlalchemy.orm import Mapped, mapped_column, relationship, deferred

from src.models import Base


class SatelliteType(Base):
    """
    卫星类型表：
    - 只存一种“卫星类型”的信息，比如 'landsat', 'modis', 'sentinel' 等。
    """
    __tablename__ = "satellite_type"
    id: Mapped[int] = mapped_column(primary_key=True, nullable=False, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True, comment="卫星名")

    images: Mapped[List["SatelliteImage"]] = relationship(back_populates="satellite_type", lazy="selectin")


class SatelliteImage(Base):
    """
    各卫星图像表的公共字段：
    """
    __tablename__ = "satellite_image"
    id: Mapped[int] = mapped_column(primary_key=True, nullable=False, autoincrement=True)
    product_id: Mapped[str] = mapped_column(String(80), nullable=False, unique=True, index=True)
    true_color_index: Mapped[Optional[List[int]]] = mapped_column(ARRAY(Integer), nullable=True, comment="真彩色波段号")
    satellite_type_id: Mapped[int] = mapped_column(ForeignKey("satellite_type.id"), nullable=False, index=True, comment="卫星类型ID")
    satellite_type: Mapped["SatelliteType"] = relationship(back_populates="images", lazy="selectin")
    quicklook: Mapped[bytes] = deferred(mapped_column(LargeBinary, nullable=True, comment="缩略图"))


class NumpyArray(TypeDecorator):
    """
    把 np.ndarray <-> bytes 自动互转。
    使用 np.save / np.load，格式稳定、跨语言相对友好（至少可被其他语言解析）。
    """
    impl = LargeBinary
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if not isinstance(value, np.ndarray):
            raise TypeError(f"Expected np.ndarray, got {type(value)}")

        buf = io.BytesIO()
        # allow_pickle=False 更安全、更可控
        np.save(buf, value, allow_pickle=False)
        return buf.getvalue()

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        buf = io.BytesIO(value)
        return np.load(buf, allow_pickle=False)


class LandsatImage(Base):
    """
    Landsat 影像表：
    - 把 numpy 数组转 bytes 存 LargeBinary
    - 同时保存 shape 和 dtype，便于恢复
    """
    __tablename__ = "landsat_image"
    id: Mapped[int] = mapped_column(primary_key=True, nullable=False, autoincrement=True)
    satellite_image_id: Mapped[int] = mapped_column(ForeignKey("satellite_image.id"), nullable=False, index=True, comment="卫星类型ID")

    # 全色图像
    pan_arr: Mapped[Optional[np.ndarray]] = deferred(mapped_column(NumpyArray(), nullable=True, comment="全色numpy数组"))
    # 多光谱图像
    msi_arr: Mapped[Optional[np.ndarray]] = deferred(mapped_column(NumpyArray(), nullable=True, comment="多光谱图像数组的二进制数据"))
    # TIRS 热红外
    tirs_arr: Mapped[Optional[np.ndarray]] = deferred(mapped_column(NumpyArray(), nullable=True, comment="TIRS 图像数组的二进制数据"))


class ModisImage(Base):
    """
    MODIS 影像表：
    - 分分辨率存储（250m/500m/1000m 反射 + 1000m 热辐射）
    - 同样用 bytes + shape + dtype 方式存 numpy 数组
    """
    __tablename__ = "modis_image"

    id: Mapped[int] = mapped_column(primary_key=True, nullable=False, autoincrement=True)
    satellite_image_id: Mapped[int] = mapped_column(ForeignKey("satellite_image.id"), nullable=False, index=True, comment="卫星类型ID")

    # 250m 反射
    arr_250m: Mapped[Optional[np.ndarray]] = deferred(mapped_column(NumpyArray(), nullable=True, comment="250m 图像数组的二进制数据"))
    arr_250m_uncert: Mapped[Optional[np.ndarray]] = deferred(mapped_column(NumpyArray(), nullable=True, comment="250m 不确定度索引数组的二进制数据"))

    # 500m 反射
    arr_500m: Mapped[Optional[np.ndarray]] = deferred(mapped_column(NumpyArray(), nullable=True, comment="500m 图像数组的二进制数据"))
    arr_500m_uncert: Mapped[Optional[np.ndarray]] = deferred(mapped_column(NumpyArray(), nullable=True, comment="500m 不确定度索引数组的二进制数据"))

    # 1000m 反射
    arr_1000m: Mapped[Optional[np.ndarray]] = deferred(mapped_column(NumpyArray(), nullable=True, comment="1000m 反射图像数组的二进制数据"))
    arr_1000m_uncert: Mapped[Optional[np.ndarray]] = deferred(mapped_column(NumpyArray(), nullable=True, comment="1000m 反射不确定度索引数组的二进制数据"))

    # 1000m 热辐射（Emissive）
    arr_1000m_emi: Mapped[Optional[np.ndarray]] = deferred(mapped_column(NumpyArray(), nullable=True, comment="1000m 热辐射图像数组的二进制数据"))
    arr_1000m_emi_uncert: Mapped[Optional[np.ndarray]] = deferred(mapped_column(NumpyArray(), nullable=True, comment="1000m 热辐射不确定度索引数组的二进制数据"))

import enum
from datetime import datetime

from sqlalchemy import String, DateTime, func, Enum, Integer, JSON, ForeignKey, Boolean, Text, Float
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


# 创建声明式基类
class Base(DeclarativeBase):
    # 所有表均拥有的列
    create_time: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    update_time: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())


class Format(enum.StrEnum):
    GeoTIFF = "GeoTIFF"
    HDF = "HDF"
    JP2 = "JP2"

    @classmethod
    def _missing_(cls, value: str):
        value = value.lower().lstrip(".")
        mapping = {
            "geotiff": cls.GeoTIFF,
            "tif": cls.GeoTIFF,
            "tiff": cls.GeoTIFF,
            "hdf": cls.HDF,
            "jp2": cls.JP2,
        }
        return mapping.get(value)


class Stretch(enum.StrEnum):
    Optim_Linear = "optim_linear"
    Linear_Percent = "linear_percent"


class Image(Base):
    __tablename__ = "image"
    # 图像文件 sha256 哈希值
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    # 用户上传的原始文件名
    filename: Mapped[str] = mapped_column(String(100))
    format: Mapped[Format] = mapped_column(Enum(Format))
    size: Mapped[int] = mapped_column(Integer)
    width: Mapped[int] = mapped_column(Integer)
    height: Mapped[int] = mapped_column(Integer)
    band_count: Mapped[int] = mapped_column(Integer)
    band_names: Mapped[list[str]] = mapped_column(JSON)
    data_type: Mapped[str] = mapped_column(String(20))
    nodata: Mapped[float | None] = mapped_column(Float)
    projection: Mapped[str | None] = mapped_column(Text)
    x_resolution: Mapped[float | None] = mapped_column(Float)
    y_resolution: Mapped[float | None] = mapped_column(Float)
    bounds: Mapped[list[float] | None] = mapped_column(JSON)
    storage_path: Mapped[str] = mapped_column(String(300))
    thumbnail_path: Mapped[str] = mapped_column(String(300))

    layers: Mapped[list["Layer"]] = relationship(
        back_populates="image",
        cascade="all, delete-orphan",
    )
    ndvi: Mapped["NDVI"] = relationship(
        back_populates="image",
        foreign_keys=lambda: [NDVI.image_id],
        cascade="all, delete-orphan",
    )


class Layer(Base):
    __tablename__ = "layer"
    # UUID
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    image_id = mapped_column(ForeignKey("image.id"))  # 外键可自动推断类型，无需注释
    # 配置 JSON 的 sha256 哈希值
    # 不能做 id，否做无法使用默认配置多次添加图层
    config_hash: Mapped[str] = mapped_column(String(64))
    name: Mapped[str] = mapped_column(String(100))
    order: Mapped[int] = mapped_column(Integer)
    visible: Mapped[bool] = mapped_column(Boolean)
    bands: Mapped[list[int]] = mapped_column(JSON)
    stretch_type: Mapped[Stretch] = mapped_column(Enum(Stretch))
    stretch_range: Mapped[int | None] = mapped_column(Integer)
    scale_params: Mapped[list[list[int]] | None] = mapped_column(JSON)
    tile_path: Mapped[str] = mapped_column(String(100))

    image: Mapped["Image"] = relationship(back_populates="layers")


class NDVI(Base):
    __tablename__ = "ndvi"

    # uuid
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    # 真正的结果存在 image 表中，id 为 image_id
    image_id: Mapped[str] = mapped_column(ForeignKey("image.id"))
    red: Mapped[int] = mapped_column(Integer)
    nir: Mapped[int] = mapped_column(Integer)

    red_image_id = mapped_column(ForeignKey("image.id"))  # 外键可自动推断类型，无需注释
    nir_image_id = mapped_column(ForeignKey("image.id"))

    image: Mapped["Image"] = relationship(back_populates="ndvi", foreign_keys=[image_id])

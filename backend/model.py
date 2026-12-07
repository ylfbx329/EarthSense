import enum
from datetime import datetime

from sqlalchemy import String, DateTime, func, Enum, Integer, JSON, ForeignKey, Boolean, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


# 创建声明式基类
class Base(DeclarativeBase):
    # 所有表均拥有的列
    create_time: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    update_time: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())


class Format(enum.StrEnum):
    GeoTIFF = "geotiff"
    HDF = "hdf"
    JP2 = "jp2"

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
    # band_names: Mapped[list[str]] = mapped_column(List[])
    data_type: Mapped[str] = mapped_column(String(20))
    nodata: Mapped[int | None] = mapped_column(Integer)
    projection: Mapped[str | None] = mapped_column(Text)
    x_resolution: Mapped[float | None] = mapped_column(Integer)
    y_resolution: Mapped[float | None] = mapped_column(Integer)
    bounds: Mapped[list[float] | None] = mapped_column(JSON)
    storage_path: Mapped[str] = mapped_column(String(100))
    thumbnail_path: Mapped[str | None] = mapped_column(String(100))

    layers: Mapped[list["Layer"] | None] = relationship(back_populates="image")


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

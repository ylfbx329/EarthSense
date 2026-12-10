from datetime import datetime

from pydantic import BaseModel, ConfigDict, computed_field, field_serializer

from backend.model import Format


class ImageRead(BaseModel):
    # ImageRead.model_validate(image_orm) 便于使用此方法创建对象
    model_config = ConfigDict(from_attributes=True)

    id: str
    filename: str
    format: Format
    size: int
    width: int
    height: int
    band_count: int
    band_names: list[str]
    data_type: str
    nodata: int | None
    projection: str | None
    x_resolution: float | None
    y_resolution: float | None
    bounds: list[float] | None
    create_time: datetime

    # 计算字段
    @computed_field
    @property
    def thumbnail_url(self) -> str:
        return f"/images/{self.id}/thumbnail"


class ImageDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    filename: str
    format: Format
    size: int
    width: int
    height: int
    band_count: int
    band_names: list[str]
    data_type: str
    nodata: int
    x_resolution: float
    y_resolution: float
    bounds: list[float]
    create_time: datetime

    # 计算字段
    @computed_field
    @property
    def thumbnail_url(self) -> str:
        return f"/images/{self.id}/thumbnail"

    @field_serializer("x_resolution", "y_resolution", "bounds")
    def serialize_bounds(self, value: float | list[float]):
        if isinstance(value, list):
            return f"[{', '.join(f'{v:.2f}' for v in value)}]"
        return f"{value:.2f}"

    @field_serializer("create_time")
    def serialize_time(self, value: datetime):
        return value.strftime("%Y-%m-%d %H:%M:%S")


class LayerCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    image_id: str
    name: str
    order: int
    visible: bool
    bands: list[int]
    stretch_type: str
    stretch_range: int | None = None


class LayerUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str | None = None
    order: int | None = None
    visible: bool | None = None
    bands: list[int] | None = None
    stretch_type: str | None = None
    stretch_range: int | None = None


class LayerRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    image_id: str
    config_hash: str  # 仅用于 leaflet tile 链接缓存失效
    name: str
    order: int
    visible: bool
    bands: list[int]
    stretch_type: str
    stretch_range: int | None = None

    # 计算字段，供缩略图展示
    @computed_field
    @property
    def thumbnail_url(self) -> str:
        return f"/images/{self.image_id}/thumbnail"


class NDVICreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    red_image_id: str
    nir_image_id: str
    red: int
    nir: int
    filename: str

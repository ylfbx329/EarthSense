from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field, computed_field, AliasPath


class ImageReq(BaseModel):
    """
    通用查询参数：支持按卫星类型、product_id 模糊匹配、分页。
    你后面加时间/bbox/cloud 等元数据时，也是在这里加字段。
    """
    product_id: str | None = None
    satellite_type: List[str] = []


class SatelliteTypeResp(BaseModel):
    id: int
    name: str


class ImageResp(BaseModel):
    id: int
    product_id: str

    # 从 obj.satellite_type.name 读取，但响应里只返回 satellite_type_name
    satellite_type_name: str = Field(validation_alias=AliasPath("satellite_type", "name"))

    # quicklook 返回 url
    @computed_field
    @property
    def quicklook_url(self) -> str:
        return f"/api/images/{self.id}/quicklook"

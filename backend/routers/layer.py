import shutil
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import FileResponse
from sqlalchemy import select

from backend.db import SessionDep
from backend.model import Layer
from backend.routers.image import get_image
from backend.schema import LayerRead, LayerCreate, LayerUpdate
from backend.services.layer import make_layer, make_tile, check_layer

layer_router = APIRouter(prefix="/layers", tags=["layers"])


@layer_router.get("/{layer_id}", response_model=LayerRead)
def get_layer(session: SessionDep, layer_id: str):
    layer = session.get(Layer, layer_id)
    if layer is None:
        raise HTTPException(status_code=404, detail="未找到图层")
    return layer


LayerDep = Annotated[Layer, Depends(get_layer)]


@layer_router.post("")
def create_layer(session: SessionDep, layer: LayerCreate):
    """
    :param session:
    :param layer:
    :return: 返回 id，便于前端立刻使用 id 更新该图层
    """
    image = get_image(session, layer.image_id)
    layer_orm = make_layer(layer, image)
    session.add(layer_orm)
    return layer_orm.id


@layer_router.delete("/{layer_id}")
def delete_layer(session: SessionDep, layer: LayerDep):
    if Path(layer.tile_path).exists():
        shutil.rmtree(layer.tile_path)
    session.delete(layer)


@layer_router.put("/{layer_id}")
def update_layer(session: SessionDep, layer_orm: LayerDep, layer: LayerUpdate):
    config_fields = {"bands", "stretch_type", "stretch_range"}
    if config_fields & layer.model_fields_set:
        check_layer(layer, layer_orm)
        image = get_image(session, layer_orm.image_id)
        new_layer_orm = make_layer(layer, image)
        # 关键更新
        # 这里不能转回 LayerUpdate，因为这三个字段没定义
        layer_orm.config_hash = new_layer_orm.config_hash
        layer_orm.scale_params = new_layer_orm.scale_params
        layer_orm.tile_path = new_layer_orm.tile_path
    for key, value in layer.model_dump(exclude_unset=True).items():
        setattr(layer_orm, key, value)


@layer_router.get("", response_model=list[LayerRead])
def get_layer_list(session: SessionDep):
    result = session.execute(select(Layer))
    layers = result.scalars().all()
    layers = sorted(layers, key=lambda layer: layer.order)
    return layers


@layer_router.get("/{layer_id}/{z}/{x}/{y}.png")
def get_tile(session: SessionDep, layer: LayerDep, z: int, x: int, y: int):
    tile_path = Path(layer.tile_path, f"{z}/{x}/{y}.png")
    if not tile_path.exists():
        image = get_image(session, layer.image_id)
        make_tile(tile_path, layer, image, z, x, y)
    return FileResponse(tile_path)

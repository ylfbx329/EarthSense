import uuid
from pathlib import Path

from fastapi import HTTPException
from osgeo import gdal

from backend.config import Config
from backend.model import Layer, Image
from backend.schema import LayerCreate, LayerUpdate
from backend.utils import get_obj_hash, get_scale_params, tile_num2bound


def check_layer(layer: LayerUpdate, layer_orm: Layer):
    # 请求参数中有配置相关参数时检查是否与现有参数一致，若一致则不更新，避免重复无效更新
    config_hash = get_obj_hash(
        layer, include={
            "image_id",
            "bands",
            "stretch_type",
            "stretch_range",
        },
    )
    if config_hash == layer_orm.config_hash:
        raise HTTPException(status_code=400, detail=f"{layer_orm.name} 图层设置已更新")


def make_layer(layer: LayerCreate | LayerUpdate, image: Image):
    # 创建时 id 随机生成，更新时 id 来自 layer
    layer_dict = layer.model_dump()
    if isinstance(layer, LayerCreate):
        layer_dict["id"] = str(uuid.uuid4())
    config_hash = get_obj_hash(
        layer, include={
            "image_id",
            "bands",
            "stretch_type",
            "stretch_range",
        },
    )
    with gdal.Open(image.storage_path) as ds:
        arr = ds.ReadAsArray(band_list=layer.bands)
        scale_params = get_scale_params(arr, layer.stretch_type, layer.stretch_range, image.nodata)
    tile_path = Path(Config.args.local_storage.tile, config_hash)
    layer_orm = Layer(config_hash=config_hash, scale_params=scale_params, tile_path=str(tile_path), **layer_dict)
    return layer_orm


def make_tile(tile_path: Path, layer: Layer, image: Image, z: int, x: int, y: int):
    tile_path.parent.mkdir(parents=True, exist_ok=True)
    # 重投影
    warp_option = gdal.WarpOptions(
        format="MEM",
        srcBands=layer.bands,
        dstSRS="EPSG:3857",
        outputBounds=tile_num2bound(x, y, z),
        width=256,
        height=256,
        resampleAlg="bilinear",
        dstAlpha=True,
    )
    trans_option = gdal.TranslateOptions(
        format="PNG",
        bandList=[*layer.bands, len(layer.bands) + 1],  # 最后一个波段为 Wrap 生成的透明度波段
        width=256,
        height=256,
        resampleAlg="bilinear",
        outputType=gdal.GDT_Byte,
        scaleParams=[*layer.scale_params, [0, 255, 0, 255]],  # 透明度波段不拉伸
    )
    with gdal.Warp("", image.storage_path, options=warp_option) as ds:
        gdal.Translate(str(tile_path), ds, options=trans_option)
    # 删除多余 xml 文件
    Path(f"{tile_path}.aux.xml").unlink(missing_ok=True)

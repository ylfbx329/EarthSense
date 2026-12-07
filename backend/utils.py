import hashlib
import json
import math
from pathlib import Path

import numpy as np
from fastapi import HTTPException
from pydantic import BaseModel
from sqlalchemy import select

from backend.db import SessionDep
from backend.model import Layer, Stretch
from backend.schema import LayerCreate, LayerUpdate


def get_obj_hash(obj: BaseModel, include=None):
    json_str = json.dumps(obj.model_dump(include=include), sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(json_str.encode("utf-8")).hexdigest()


def check_layer(session: SessionDep, layer: LayerCreate | LayerUpdate):
    if isinstance(layer, LayerCreate):
        # 检查是否已存在相同配置图层
        config_hash = get_obj_hash(layer, include={
            "image_id",
            "bands",
            "stretch_type",
            "stretch_range",
        })
        result = session.execute(select(Layer).where(Layer.config_hash == config_hash))
        layer_orm = result.scalar_one_or_none()
        if layer_orm is not None:
            raise HTTPException(status_code=400, detail=f"该图层已创建，参见 {layer_orm.name}")
    elif isinstance(layer, LayerUpdate):
        # 不能与上个分支合并，合并后全局不可创建相同图层
        layer_orm = session.get(Layer, layer.id)
        config_hash = get_obj_hash(layer, include={
            "image_id",
            "bands",
            "stretch_type",
            "stretch_range",
        })
        if config_hash == layer_orm.config_hash:
            raise HTTPException(status_code=400, detail=f"{layer_orm.name} 图层设置已更新")


def get_scale_params(arr, stretch_type, stretch_range=None, nodata=None):
    """
    计算拉伸参数
    ENVI 最优拉伸参数，参考：https://www.nv5geospatialsoftware.com/docs/BackgroundStretchTypes.html#Optimize
    线性百分比拉伸参数，参考
    :param arr: c h w
    :return:
    """
    params = []
    if arr.ndim == 2:
        arr = arr[None, :]
    if stretch_type == Stretch.Optim_Linear:
        for band in arr:
            if nodata is not None:
                band = band[band != nodata]
            a, b = np.percentile(band, (2.5, 99))
            c = a - 0.1 * (b - a)
            d = b + 0.5 * (b - a)
            params.append([c, d, 0, 255])
    elif stretch_type == Stretch.Linear_Percent:
        for band in arr:
            if nodata is not None:
                band = band[band != nodata]
            a, b = np.percentile(band, (stretch_range, 100 - stretch_range))
            params.append([a, b, 0, 255])
    return params


def tile_num2bound(x, y, z):
    half = math.pi * 6378137
    n = 2 ** z
    size = 2 * half / n
    xmin = -half + x * size
    xmax = xmin + size
    ymax = half - y * size
    ymin = ymax - size
    return [xmin, ymin, xmax, ymax]


if __name__ == '__main__':
    # path = Path(r'E:\program\EarthSense\data\satellite\modis\MOD02HKM.A2025342.0030.061.2025342131712.hdf')
    # path = Path(r'E:\program\EarthSense\data\satellite\landsat\LC08_L1TP_117028_20251127_20251203_02_T2\LC08_L1TP_117028_20251127_20251203_02_T2_B1.TIF')
    path = Path(
        r'E:\program\EarthSense\data\satellite\sentinel_2\S2B_MSIL2A_20251205T022959_N0511_R046_T51TYL_20251205T040026.SAFE\GRANULE\L2A_T51TYL_A045689_20251205T023000\IMG_DATA\R10m\T51TYL_20251205T022959_AOT_10m.jp2')

import hashlib
import json
import math
from pathlib import Path

import numpy as np
from pydantic import BaseModel

from backend.model import Stretch


def get_obj_hash(obj: BaseModel, include=None):
    json_str = json.dumps(obj.model_dump(include=include), sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(json_str.encode("utf-8")).hexdigest()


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


def compute_ndvi(red: np.ndarray, nir: np.ndarray, nodata=None):
    """
    :param red:
    :param nir:
    :param nodata: [red nodata, nir nodata]
    :return:
    """
    if nodata is None:
        mask = np.zeros_like(red, dtype=bool)
    else:
        mask = (red == nodata[0]) | (nir == nodata[1])
    eps = np.finfo(red.dtype).eps
    ndvi = (nir - red) / np.maximum((nir + red), eps)
    ndvi = np.where(mask, -9999.0, ndvi)
    return ndvi


if __name__ == '__main__':
    # path = Path(r'E:\program\EarthSense\data\satellite\modis\MOD02HKM.A2025342.0030.061.2025342131712.hdf')
    # path = Path(r'E:\program\EarthSense\data\satellite\landsat\LC08_L1TP_117028_20251127_20251203_02_T2\LC08_L1TP_117028_20251127_20251203_02_T2_B1.TIF')
    path = Path(
        r'E:\program\EarthSense\data\satellite\sentinel_2\S2B_MSIL2A_20251205T022959_N0511_R046_T51TYL_20251205T040026.SAFE\GRANULE\L2A_T51TYL_A045689_20251205T023000\IMG_DATA\R10m'
        r'\T51TYL_20251205T022959_AOT_10m.jp2',
    )

import hashlib
import json
import math
from pathlib import Path

import numpy as np
from fastapi import HTTPException
from osgeo import gdal, osr
from pydantic import BaseModel
from sqlalchemy import select

from backend.config import Config
from backend.db import SessionDep
from backend.model import Image, Format, Layer, Stretch
from backend.schema import LayerCreate, LayerUpdate

gdal.UseExceptions()
gdal.AllRegister()


def check_image(image_path: Path):
    # 检查本地是否存在
    with image_path.open("rb") as f:
        id = hashlib.file_digest(f, "sha256").hexdigest()
    storage_path = Path(Config.args.local_storage.image, f"{id}{image_path.suffix.lower()}")
    if storage_path.exists():
        raise HTTPException(status_code=400, detail=f"{image_path.name} 已存在，请勿重复上传！")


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
            raise HTTPException(status_code=400, detail=f"该图层已创建，参见 {layer_orm.name}")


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


def create_thumbnail(ds: gdal.Dataset, thumbnail_path):
    width, height, band_count = ds.RasterXSize, ds.RasterYSize, ds.RasterCount
    if band_count < 3:
        band_list = [1]
    else:
        band_list = [1, 2, 3]

    # 计算 ENVI 最优拉伸参数
    scale_params = []
    for band_index in band_list:
        band = ds.GetRasterBand(band_index)
        arr = band.ReadAsArray()
        nodata = band.GetNoDataValue()

        # 排除 NaN 和 Inf
        valid = np.isfinite(arr)
        # 排除 NoData 像元
        if nodata is not None:
            valid &= arr != nodata
        arr = arr[valid]

        a, b = np.percentile(arr, (2.5, 99))
        c = a - 0.1 * (b - a)
        d = b + 0.5 * (b - a)
        scale_params.append([c, d, 0, 255])
    options = gdal.TranslateOptions(
        format="JPEG",
        width=512 if width >= height else 0,
        height=512 if height > width else 0,
        bandList=band_list,
        # resampleAlg="average",
        outputType=gdal.GDT_Byte,
        scaleParams=scale_params
    )

    gdal.Translate(
        thumbnail_path,
        ds,
        options=options
    )
    # 删除多余 xml 文件
    Path(f"{thumbnail_path}.aux.xml").unlink(missing_ok=True)


def create_image(image_path):
    with image_path.open("rb") as f:
        id = hashlib.file_digest(f, "sha256").hexdigest()
    filename = image_path.name
    format = Format(image_path.suffix)
    size = image_path.stat().st_size
    storage_path = Path(Config.args.local_storage.image, f"{id}{image_path.suffix.lower()}")
    thumbnail_path = Path(Config.args.local_storage.thumbnail, f"{id}_thumb.jpg")

    with gdal.Open(str(image_path)) as ds:
        driver = ds.GetDriver().ShortName
        print(driver)
        if driver == "GTiff" or (driver.startswith("JP2") or driver == "JPEG2000"):
            width, height, band_count = ds.RasterXSize, ds.RasterYSize, ds.RasterCount

            band = ds.GetRasterBand(1)
            data_type = gdal.GetDataTypeName(band.DataType)

            nodata = band.GetNoDataValue()

            wkt = ds.GetProjection()
            srs = osr.SpatialReference(wkt=wkt)
            srs.AutoIdentifyEPSG()
            epsg = srs.GetAuthorityCode(None)
            crs = f"EPSG:{epsg}"

            gt = ds.GetGeoTransform(can_return_null=True)
            if gt is not None:
                x_resolution, y_resolution = gt[1], abs(gt[5])
            else:
                x_resolution, y_resolution = None, None

            bounds = None

            create_thumbnail(ds, thumbnail_path)


        elif driver in ("HDF4", "HDF4Image", "HDF5", "HDF5Image"):
            subdatasets = ds.GetSubDatasets()
            band_count = 0
            for i, (name, desc) in enumerate(subdatasets):
                if name.endswith("_RefSB"):
                    with gdal.Open(name) as sub_ds:
                        width, height = sub_ds.RasterXSize, sub_ds.RasterYSize
                        band_count += sub_ds.RasterCount

                        band = sub_ds.GetRasterBand(1)
                        data_type = gdal.GetDataTypeName(band.DataType)

                        nodata = band.GetNoDataValue()

                        crs = None

                        gt = sub_ds.GetGeoTransform(can_return_null=True)
                        if gt is not None:
                            x_resolution, y_resolution = gt[1], abs(gt[5])
                        else:
                            x_resolution, y_resolution = None, None

                        bounds = None

                        create_thumbnail(sub_ds, thumbnail_path)

    image = Image(id=id, filename=filename, format=format, size=size,
                  width=width, height=height, band_count=band_count, data_type=data_type, nodata=nodata,
                  crs=crs, x_resolution=x_resolution, y_resolution=y_resolution, bounds=bounds,
                  storage_path=str(storage_path), thumbnail_path=str(thumbnail_path))

    return image


if __name__ == '__main__':
    # path = Path(r'E:\program\EarthSense\data\satellite\modis\MOD02HKM.A2025342.0030.061.2025342131712.hdf')
    # path = Path(r'E:\program\EarthSense\data\satellite\landsat\LC08_L1TP_117028_20251127_20251203_02_T2\LC08_L1TP_117028_20251127_20251203_02_T2_B1.TIF')
    path = Path(
        r'E:\program\EarthSense\data\satellite\sentinel_2\S2B_MSIL2A_20251205T022959_N0511_R046_T51TYL_20251205T040026.SAFE\GRANULE\L2A_T51TYL_A045689_20251205T023000\IMG_DATA\R10m\T51TYL_20251205T022959_AOT_10m.jp2')

    create_image(path)

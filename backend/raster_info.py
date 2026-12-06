import os
from pathlib import Path

import numpy as np
from osgeo import gdal, osr

# 告诉 gdal 插件在哪
os.environ["GDAL_DRIVER_PATH"] = r"D:\miniconda3\envs\EarthSense\Library\lib\gdalplugins"

# 建议打开异常
gdal.UseExceptions()
gdal.AllRegister()


def optimized_linear(arr):
    a, b = np.percentile(arr, (2.5, 99))
    c = a - 0.1 * (b - a)
    d = b + 0.5 * (b - a)
    arr = (arr - c) / (d - c) * 255
    arr = np.clip(arr, 0, 255)
    return np.uint8(arr)


def read_metadata(path: str) -> dict:
    ds = gdal.Open(path)
    wkt = ds.GetProjection()
    if not wkt:
        raise ValueError("文件缺少坐标参考系统（CRS）")

    srs = osr.SpatialReference(wkt=wkt)
    srs.AutoIdentifyEPSG()
    epsg = srs.GetAuthorityCode(None)

    gt = ds.GetGeoTransform()
    w, h = ds.RasterXSize, ds.RasterYSize
    min_x, max_y = gt[0], gt[3]
    max_x, min_y = min_x + gt[1] * w, max_y + gt[5] * h  # gt[5] 通常为负

    bands = []
    for i in range(1, ds.RasterCount + 1):
        b = ds.GetRasterBand(i)
        bands.append({
            "index": i,
            "description": b.GetDescription() or f"Band {i}",
            "dtype": gdal.GetDataTypeName(b.DataType),
            "nodata": b.GetNoDataValue(),
        })

    return {
        "width": w, "height": h, "band_count": ds.RasterCount,
        "crs": f"EPSG:{epsg}" if epsg else srs.GetName(),
        "res_x": gt[1], "res_y": abs(gt[5]),
        "bounds": [min_x, min_y, max_x, max_y],  # 注意：这是影像自身 CRS 下的坐标
        "bands": bands,
    }


def read_tiff(file_path: Path,
              band_list: list[int] | None = None) -> np.ndarray:
    """
    读取遥感影像为数组
    :param file_path: 遥感影像文件路径
    :param band_list: 波段选择
    :return: 影像数组 [H W C] | [H,W]
    """
    dataset = gdal.Open(file_path)
    if dataset is None:
        raise FileNotFoundError(f"无法打开文件: {file_path}")
    # 检查 band_list 是否合法
    if band_list is not None:
        invalid_bands = [i for i in band_list if i < 1 or i > dataset.RasterCount]
        if invalid_bands:
            raise ValueError(f"波段 {invalid_bands} 不存在于文件 {file_path} 中")
    # 设置 interleave="pixel" 返回 [H W C]
    array = dataset.ReadAsArray(band_list=band_list, interleave="pixel")
    dataset.Close()
    return array


if __name__ == "__main__":
    path = r'E:\program\EarthSense\data\satellite\landsat\LC08_L1TP_117028_20251127_20251203_02_T2\LC08_L1TP_117028_20251127_20251203_02_T2_B1.TIF'
    # path = r'E:\program\EarthSense\data\satellite\modis\MOD02HKM.A2025342.0030.061.2025342131712.hdf'
    # path = r'E:\program\EarthSense\data\satellite\sentinel_2\S2B_MSIL2A_20251205T022959_N0511_R046_T51TYL_20251205T040026.SAFE\GRANULE\L2A_T51TYL_A045689_20251205T023000\IMG_DATA\R10m\T51TYL_20251205T022959_AOT_10m.jp2'
    ds = gdal.Open(path)
    print("宽度:", ds.RasterXSize)  # 横向有多少个像元
    print("高度:", ds.RasterYSize)
    print("波段数:", ds.RasterCount)
    print("坐标系:", ds.GetProjectionRef())
    print("地理变换:", ds.GetGeoTransform())

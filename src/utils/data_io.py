import os
import re
from pathlib import Path
from typing import Optional, List

import numpy as np
from osgeo import gdal
from scipy.ndimage import zoom

from src.config import Config
from src.utils.utils import arr2img, img2bytes

# 告诉 gdal 插件在哪
os.environ["GDAL_DRIVER_PATH"] = r"D:\anaconda3\envs\EarthSense\Library\lib\gdalplugins"

# 建议打开异常
gdal.UseExceptions()
gdal.AllRegister()


def read_tif_hdf(file_path: Path,
                 band_list: Optional[List[int]] = None) -> (np.ndarray, gdal.Dataset):
    """
    打开输入的遥感影像文件
    :param file_path:
    :param band_list:
    :return: array, dataset
    """
    dataset = gdal.Open(file_path)
    if dataset is None:
        raise FileNotFoundError(f"无法打开文件: {file_path}")
    # 检查 band_list 是否合法
    if band_list is not None:
        invalid_bands = [i for i in band_list if i < 1 or i > dataset.RasterCount]
        if invalid_bands:
            raise ValueError(f"波段 {invalid_bands} 不存在于文件 {file_path} 中")
    array = dataset.ReadAsArray(band_list=band_list)
    del dataset
    return array


def save_tiff(image: np.ndarray,
              file_path: str,
              dataset: gdal.Dataset = None):
    channel, height, width = image.shape
    # 创建输出文件
    driver = gdal.GetDriverByName("GTiff")
    eType = gdal.GDT_Float32
    if dataset:
        eType = dataset.GetRasterBand(1).DataType
    out_dataset = driver.Create(file_path, width, height, channel, eType=eType)
    if out_dataset is None:
        raise IOError(f"无法创建输出文件: {file_path}")
    # 写入地理和投影信息
    if dataset is not None:
        out_dataset.SetGeoTransform(dataset.GetGeoTransform())
        out_dataset.SetProjection(dataset.GetProjection())
    # 写入变换的波段数据
    for i in range(1, channel + 1):
        out_dataset.GetRasterBand(i).WriteArray(image[i - 1])


def arr2quicklook(arr: np.ndarray, quicklook_shape: int = None):
    """

    :param arr: (3 h w) RGB顺序排列 | (h w) 灰度
    :param quicklook_shape:
    :return:
    """
    if quicklook_shape is None:
        quicklook_shape = Config.args.quicklook
    min_edge = min(arr.shape[-1], arr.shape[-2])
    factor = quicklook_shape / min_edge
    if len(arr.shape) == 3:
        factor = (1, factor, factor)
    else:
        factor = (factor, factor)
    quicklook_arr = zoom(arr, zoom=factor)
    quicklook = arr2img(quicklook_arr, channel_first=True)
    return quicklook


def read_landsat(file_path: Path):
    """

    :param file_path: landsat文件夹LC09_L1TP_117028_20251205_20251205_02_T1的路径
    :return: data
    """
    product_id = file_path.stem
    pan_arr = None
    msi_arr = []
    tirs_arr = []
    true_color_idx = [4, 3, 2]
    quicklook_arr_dict = {}

    # 遍历所有文件
    for child in file_path.iterdir():
        # 波段数据
        if child.suffix == ".TIF" and re.search(r"_B\d+$", child.stem):
            # 波段号，替代字典序
            band_idx = int(re.search(r"_B(\d+)$", child.stem).group(1))
            arr = read_tif_hdf(child)
            if band_idx == 8:
                pan_arr = arr
            elif band_idx == 10 or band_idx == 11:
                tirs_arr.append({
                    "band_idx": band_idx,
                    "arr": arr
                })
            else:
                msi_arr.append({
                    "band_idx": band_idx,
                    "arr": arr
                })
            if band_idx in true_color_idx:
                quicklook_arr_dict[band_idx] = arr

    # 按波段号排序
    msi_arr.sort(key=lambda x: x["band_idx"])
    msi_arr = np.stack([x["arr"] for x in msi_arr])
    tirs_arr.sort(key=lambda x: x["band_idx"])
    tirs_arr = np.stack([x["arr"] for x in tirs_arr])
    quicklook_arr = np.stack([quicklook_arr_dict[idx] for idx in true_color_idx])
    quicklook = arr2quicklook(quicklook_arr)
    quicklook = img2bytes(quicklook)
    data = {
        "product_id": product_id,
        "pan_arr": pan_arr,
        "msi_arr": msi_arr,
        "tirs_arr": tirs_arr,
        "quicklook": quicklook
    }
    return data


def read_modis(file_path: Path):
    """

    :param file_path: MODIS文件MOD02HKM.A2025342.0030.061.2025342131712.hdf的路径
    :return: data
    """
    product_id = file_path.stem
    arrs = []
    true_color_idx = [1, 4, 3]
    quicklook_arr = []
    quicklook_shape = (3, 256, 256)
    data = {
        "product_id": product_id,
        "arr_250m": None,
        "arr_250m_uncert": None,
        "arr_500m": None,
        "arr_500m_uncert": None,
        "arr_1000m": None,
        "arr_1000m_uncert": None,
        "arr_1000m_emi": None,
        "arr_1000m_emi_uncert": None,
        "quicklook": None
    }

    dataset = gdal.Open(file_path)
    if dataset is None:
        raise FileNotFoundError(f"无法打开文件: {file_path}")
    subdatasets = dataset.GetSubDatasets()
    for i, (name, desc) in enumerate(subdatasets):
        arrs.append(read_tif_hdf(name))
    del dataset

    if "MOD02QKM" in product_id:
        # EV_250_RefSB (2, 8160, 5416)
        # EV_250_RefSB_Uncert_Indexes (2, 8160, 5416)
        arr_250m, arr_250m_uncert = arrs
        data["arr_250m"] = arr_250m
        data["arr_250m_uncert"] = arr_250m_uncert
        quicklook_arr = arr_250m[0]
    elif "MOD02HKM" in product_id:
        # EV_500_RefSB (5, 4080, 2708)
        # EV_500_RefSB_Uncert_Indexes (5, 4080, 2708)
        # EV_250_Aggr500_RefSB (2, 4080, 2708)
        # EV_250_Aggr500_RefSB_Uncert_Indexes (2, 4080, 2708)
        # EV_250_Aggr500_RefSB_Samples_Used (2, 4080, 2708)
        arr_500m, arr_500m_uncert, arr_250_2_500, *_ = arrs
        data["arr_500m"] = arr_500m
        data["arr_500m_uncert"] = arr_500m_uncert
        quicklook_arr = np.stack([arr_250_2_500[0], arr_500m[1], arr_500m[0]])
    elif "MOD021KM" in product_id:
        # EV_1KM_RefSB (15, 2040, 1354)
        # EV_1KM_RefSB_Uncert_Indexes (15, 2040, 1354)
        # EV_1KM_Emissive (16, 2040, 1354)
        # EV_1KM_Emissive_Uncert_Indexes (16, 2040, 1354)
        # EV_250_Aggr1km_RefSB (2, 2040, 1354)
        # EV_250_Aggr1km_RefSB_Uncert_Indexes (2, 2040, 1354)
        # EV_250_Aggr1km_RefSB_Samples_Used (2, 2040, 1354)
        # EV_500_Aggr1km_RefSB (5, 2040, 1354)
        # EV_500_Aggr1km_RefSB_Uncert_Indexes (5, 2040, 1354)
        # EV_500_Aggr1km_RefSB_Samples_Used (5, 2040, 1354)
        # Height (408, 271)
        # SensorZenith (408, 271)
        # SensorAzimuth (408, 271)
        # Range (408, 271)
        # SolarZenith (408, 271)
        # SolarAzimuth (408, 271)
        # gflags (408, 271)
        # EV_Band26 (2040, 1354)
        # EV_Band26_Uncert_Indexes (2040, 1354)
        arr_1000m, arr_1000m_uncert, arr_1000m_emi, arr_1000m_emi_uncert, arr_250_2_1000, _, _, arr_500_2_1000, *_ = arrs
        data["arr_1000m"] = arr_1000m
        data["arr_1000m_uncert"] = arr_1000m_uncert
        data["arr_1000m_emi"] = arr_1000m_emi
        data["arr_1000m_emi_uncert"] = arr_1000m_emi_uncert
        quicklook_arr = np.stack([arr_250_2_1000[0], arr_500_2_1000[1], arr_500_2_1000[0]])
    else:
        raise ValueError(f"{product_id} 产品类型暂不支持！")
    data["quicklook"] = img2bytes(arr2quicklook(quicklook_arr))
    return data


if __name__ == '__main__':
    cfg_path = Path("E:\program\EarthSense\config\config.yaml")
    Config.read_cfg(cfg_path)

    # landsat
    # data = read_landsat(Path("E:\program\EarthSense\data\satellite\landsat\LC08_L1TP_117028_20251127_20251203_02_T2"))
    # print(data["product_id"])

    # modis
    data = read_modis(Path("E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0205.061.2025342131706.hdf"))
    print(data["product_id"])
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD02HKM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:EV_500_RefSB (5, 4080, 2708)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD02HKM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:EV_500_RefSB_Uncert_Indexes (5, 4080, 2708)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD02HKM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:EV_250_Aggr500_RefSB (2, 4080, 2708)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD02HKM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:EV_250_Aggr500_RefSB_Uncert_Indexes (2, 4080, 2708)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD02HKM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:EV_250_Aggr500_RefSB_Samples_Used (2, 4080, 2708)
    # MOD02HKM.A2025342.0030.061.2025342131712

    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD02QKM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:EV_250_RefSB (2, 8160, 5416)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD02QKM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:EV_250_RefSB_Uncert_Indexes (2, 8160, 5416)
    # MOD02QKM.A2025342.0030.061.2025342131712

    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:EV_1KM_RefSB (15, 2040, 1354)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:EV_1KM_RefSB_Uncert_Indexes (15, 2040, 1354)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:EV_1KM_Emissive (16, 2040, 1354)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:EV_1KM_Emissive_Uncert_Indexes (16, 2040, 1354)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:EV_250_Aggr1km_RefSB (2, 2040, 1354)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:EV_250_Aggr1km_RefSB_Uncert_Indexes (2, 2040, 1354)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:EV_250_Aggr1km_RefSB_Samples_Used (2, 2040, 1354)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:EV_500_Aggr1km_RefSB (5, 2040, 1354)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:EV_500_Aggr1km_RefSB_Uncert_Indexes (5, 2040, 1354)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:EV_500_Aggr1km_RefSB_Samples_Used (5, 2040, 1354)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:Height (408, 271)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:SensorZenith (408, 271)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:SensorAzimuth (408, 271)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:Range (408, 271)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:SolarZenith (408, 271)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:SolarAzimuth (408, 271)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:gflags (408, 271)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:EV_Band26 (2040, 1354)
    # HDF4_EOS:EOS_SWATH:"E:\program\EarthSense\data\satellite\MODIS\MOD021KM.A2025342.0030.061.2025342131712.hdf":MODIS_SWATH_Type_L1B:EV_Band26_Uncert_Indexes (2040, 1354)
    # MOD021KM.A2025342.0030.061.2025342131712

    pass

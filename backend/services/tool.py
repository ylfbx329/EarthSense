import shutil
import tempfile
from pathlib import Path

from osgeo import gdal

from backend.model import Image
from backend.schema import NDVICreate
from backend.services.image import create_image
from backend.utils import compute_ndvi


def create_ndvi_image(setting: NDVICreate, red_image: Image, nir_image: Image):
    with (
        gdal.Open(red_image.storage_path) as red_ds,
        gdal.Open(nir_image.storage_path) as nir_ds
    ):
        red_band = red_ds.GetRasterBand(setting.red)
        nir_band = nir_ds.GetRasterBand(setting.nir)
        red_arr = red_band.ReadAsArray().astype(float)
        nir_arr = nir_band.ReadAsArray().astype(float)
        nodata = [red_image.nodata, red_image.nodata]
        ndvi = compute_ndvi(red_arr, nir_arr, nodata)
        with tempfile.TemporaryDirectory() as temp_dir:
            width = red_ds.RasterXSize
            height = red_ds.RasterYSize
            driver = gdal.GetDriverByName("GTiff")
            temp_file = Path(temp_dir) / str(setting.filename)
            with driver.Create(str(temp_file), width, height, 1, eType=gdal.GDT_Float32) as out_dataset:
                out_dataset.SetGeoTransform(red_ds.GetGeoTransform())
                out_dataset.SetProjection(red_ds.GetProjection())
                ndvi_band = out_dataset.GetRasterBand(1)
                ndvi_band.SetNoDataValue(-9999.0)
                ndvi_band.WriteArray(ndvi)
            image = create_image(temp_file)
            shutil.move(temp_file, image.storage_path)
    return image

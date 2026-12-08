import hashlib
from pathlib import Path

from fastapi import HTTPException
from osgeo import gdal, osr

from backend.config import Config
from backend.model import Format, Image, Stretch
from backend.utils import get_scale_params


def check_image(image_path: Path):
    # 检查本地是否存在相同影像文件
    with image_path.open("rb") as f:
        id = hashlib.file_digest(f, "sha256").hexdigest()
    storage_path = Path(Config.args.local_storage.image, f"{id}{image_path.suffix.lower()}")
    if storage_path.exists():
        raise HTTPException(status_code=400, detail=f"{image_path.name} 已存在，请勿重复上传！")


def convert_to_tiff(temp_file: Path) -> list[Path]:
    paths = []
    with gdal.Open(str(temp_file)) as ds:
        driver = ds.GetDriver().ShortName
        if driver == "GTiff":
            paths.append(temp_file)
        elif driver in ("HDF4", "HDF4Image", "HDF5", "HDF5Image"):
            subdatasets = ds.GetSubDatasets()
            for i, (name, desc) in enumerate(subdatasets):
                subname = name.split(":")[-1]
                if subname.startswith("sur_refl_b0"):
                    path = temp_file.parent / f"{temp_file.stem}_{subname}.tif"
                    gdal.Translate(str(path), name, format="GTiff")
                    paths.append(path)
        elif driver.startswith("JP2") or driver == "JPEG2000":
            path = temp_file.with_suffix(".tif")
            gdal.Translate(str(path), ds, format="GTiff")
            paths.append(path)
        else:
            raise HTTPException(status_code=415, detail=f"{driver} 格式不支持")
    return paths


def create_image(image_path):
    with image_path.open("rb") as f:
        id = hashlib.file_digest(f, "sha256").hexdigest()
    filename = image_path.name
    format = Format(image_path.suffix)
    size = image_path.stat().st_size
    storage_path = Path(Config.args.local_storage.image, f"{id}{image_path.suffix.lower()}")
    thumbnail_path = Path(Config.args.local_storage.thumbnail, f"{id}_thumb.jpg")

    with gdal.Open(str(image_path)) as ds:
        width, height, band_count = ds.RasterXSize, ds.RasterYSize, ds.RasterCount

        band = ds.GetRasterBand(1)
        data_type = gdal.GetDataTypeName(band.DataType)

        nodata = band.GetNoDataValue()

        projection = ds.GetProjection()

        gt = ds.GetGeoTransform(can_return_null=True)
        if gt is not None:
            x_resolution, y_resolution = gt[1], abs(gt[5])
            corners = [
                gdal.ApplyGeoTransform(gt, 0, 0),
                gdal.ApplyGeoTransform(gt, width, 0),
                gdal.ApplyGeoTransform(gt, 0, height),
                gdal.ApplyGeoTransform(gt, width, height),
            ]
            xs, ys = zip(*corners)
            xmin, ymin = min(xs), min(ys)
            xmax, ymax = max(xs), max(ys)

            src_srs = ds.GetSpatialRef()
            dst_srs = osr.SpatialReference()
            dst_srs.ImportFromEPSG(4326)
            src_srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
            dst_srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
            transform = osr.CoordinateTransformation(src_srs, dst_srs)
            bounds = transform.TransformBounds(xmin, ymin, xmax, ymax, 21)
        else:
            x_resolution, y_resolution = None, None
            bounds = None

        band_names = [
            ds.GetRasterBand(i).GetDescription() or f"Band {i}"
            for i in range(1, ds.RasterCount + 1)
        ]

        create_thumbnail(ds, thumbnail_path)
    image = Image(
        id=id, filename=filename, format=format, size=size,
        width=width, height=height, band_count=band_count, band_names=band_names, data_type=data_type, nodata=nodata,
        projection=projection, x_resolution=x_resolution, y_resolution=y_resolution, bounds=bounds,
        storage_path=str(storage_path), thumbnail_path=str(thumbnail_path),
    )
    return image


def create_thumbnail(ds: gdal.Dataset, thumbnail_path):
    width, height, band_count = ds.RasterXSize, ds.RasterYSize, ds.RasterCount

    band_list = [1] if band_count < 3 else [1, 2, 3]
    # 计算 ENVI 最优拉伸参数
    arr = ds.ReadAsArray(band_list=band_list)
    nodata = ds.GetRasterBand(1).GetNoDataValue()
    scale_params = get_scale_params(arr, Stretch.Optim_Linear, nodata=nodata)

    options = gdal.TranslateOptions(
        format="JPEG",
        width=512 if width >= height else 0,
        height=512 if height > width else 0,
        bandList=band_list,
        resampleAlg="average",
        outputType=gdal.GDT_Byte,
        scaleParams=scale_params,
    )
    gdal.Translate(thumbnail_path, ds, options=options)

    # 删除多余 xml 文件
    Path(f"{thumbnail_path}.aux.xml").unlink(missing_ok=True)

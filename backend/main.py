import shutil
import tempfile
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from osgeo import gdal
from sqlalchemy import select

from backend.config import Config
from backend.db import engine, SessionDep
from backend.image import check_image, convert_to_tiff, create_image
from backend.model import Base, Image, Layer
from backend.schema import ImageRead, LayerCreate, LayerRead, LayerUpdate
from backend.utils import check_layer, tile_num2bound, get_scale_params, get_obj_hash

gdal.UseExceptions()
gdal.AllRegister()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时运行
    Config.read_cfg(Path("backend/config.yaml"))
    # 创建本地存储目录
    for (key, path) in Config.args.local_storage.to_dict().items():
        Path(path).mkdir(parents=True, exist_ok=True)
    Path(Config.args.db).touch(exist_ok=True)
    # 在数据库中创建表
    Base.metadata.create_all(engine)
    yield
    # 结束时运行
    pass


app = FastAPI(lifespan=lifespan)

# 允许跨域访问（前端才能请求）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.post("/upload")
def upload(session: SessionDep, file: UploadFile):
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_file = Path(temp_dir) / str(file.filename)
        with temp_file.open("wb") as f:
            shutil.copyfileobj(file.file, f)
        check_image(temp_file)
        image_paths = convert_to_tiff(temp_file)
        for path in image_paths:
            image = create_image(path)
            session.add(image)
            shutil.move(path, image.storage_path)
        temp_file.unlink(missing_ok=True)


@app.get("/images", response_model=list[ImageRead])
def get_images(session: SessionDep):
    result = session.execute(select(Image))
    images = result.scalars().all()
    data = []
    for image in images:
        item = ImageRead.model_validate(image)
        data.append(item)
    return data


@app.get("/image/{image_id}/thumbnail")
def get_thumbnail(session: SessionDep, image_id: str):
    image = session.get(Image, image_id)
    return FileResponse(str(image.thumbnail_path))


@app.delete("/image/delete/{image_id}")
def delete_image(session: SessionDep, image_id: str):
    image = session.get(Image, image_id)
    if image is None:
        raise HTTPException(status_code=404, detail="未找到图像")
    Path(image.storage_path).unlink(missing_ok=True)
    Path(image.thumbnail_path).unlink(missing_ok=True)
    session.delete(image)


@app.post("/layer/create")
def create_layer(session: SessionDep, layer: LayerCreate):
    check_layer(session, layer)

    id = uuid.uuid4().hex
    config_hash = get_obj_hash(layer, include={
        "image_id",
        "bands",
        "stretch_type",
        "stretch_range",
    })
    image = session.get(Image, layer.image_id)
    with gdal.Open(image.storage_path) as ds:
        arr = ds.ReadAsArray(band_list=layer.bands)
        scale_params = get_scale_params(arr, layer.stretch_type, layer.stretch_range, image.nodata)
    tile_path = Path(Config.args.local_storage.tile, config_hash)
    layer_orm = Layer(id=id, config_hash=config_hash, scale_params=scale_params, tile_path=str(tile_path), **layer.model_dump())
    session.add(layer_orm)
    return id


@app.delete("/layer/delete/{layer_id}")
def delete_layer(session: SessionDep, layer_id: str):
    layer = session.get(Layer, layer_id)
    if layer is None:
        raise HTTPException(status_code=404, detail="未找到图像")
    if Path(layer.tile_path).exists():
        shutil.rmtree(layer.tile_path)
    session.delete(layer)


@app.get("/layers", response_model=list[LayerRead])
def get_layers(session: SessionDep):
    result = session.execute(select(Layer))
    layers = result.scalars().all()
    layers = sorted(layers, key=lambda layer: layer.order)
    return layers


@app.put("/layer/setting")
def update_layer(session: SessionDep, layer: LayerUpdate):
    layer_orm = session.get(Layer, layer.id)
    if layer_orm is None:
        raise HTTPException(status_code=404, detail=f"图层{layer.name}不存在")

    config_fields = {"bands", "stretch_type", "stretch_range"}
    if config_fields & layer.model_fields_set:
        layer.image_id = layer_orm.image_id
        check_layer(session, layer)
        config_hash = get_obj_hash(layer, include={
            "image_id",
            "bands",
            "stretch_type",
            "stretch_range",
        })
        image = session.get(Image, layer_orm.image_id)
        with gdal.Open(image.storage_path) as ds:
            # 设置 interleave="pixel" 返回 [H W C]
            arr = ds.ReadAsArray(band_list=layer.bands)
            scale_params = get_scale_params(arr, layer.stretch_type, layer.stretch_range, image.nodata)

        layer_orm.config_hash = config_hash
        layer_orm.scale_params = scale_params
        layer_orm.tile_path = str(Path(Config.args.local_storage.tile, config_hash))

    for key, value in layer.model_dump(exclude_unset=True).items():
        setattr(layer_orm, key, value)


@app.get("/layer/{layer_id}", response_model=LayerRead)
def get_layer(session: SessionDep, layer_id: int):
    layer = session.get(Layer, layer_id)
    return layer


@app.get("/layer/{layer_id}/{z}/{x}/{y}.png")
def get_tile(session: SessionDep, layer_id: str, z: int, x: int, y: int):
    layer = session.get(Layer, layer_id)
    tile_path = Path(layer.tile_path, f"{z}/{x}/{y}.png")
    if tile_path.exists():
        return FileResponse(tile_path)

    tile_path.parent.mkdir(parents=True, exist_ok=True)
    # 获取原始图像、重投影、
    layer = session.get(Layer, layer_id)
    image = layer.image
    # 重投影
    bound = tile_num2bound(x, y, z)
    band_list = layer.bands
    warp_option = gdal.WarpOptions(
        format="MEM",
        srcBands=layer.bands,
        dstSRS="EPSG:3857",
        outputBounds=bound,
        width=256,
        height=256,
        resampleAlg="bilinear",
        dstAlpha=True,
    )
    ds = gdal.Warp(
        "",
        image.storage_path,
        options=warp_option
    )

    trans_option = gdal.TranslateOptions(
        format="PNG",
        bandList=[*layer.bands, ds.RasterCount],  # 最后一个波段为 Wrap 生成的透明度波段
        width=256,
        height=256,
        resampleAlg="bilinear",
        outputType=gdal.GDT_Byte,
        scaleParams=[
            *layer.scale_params,
            [0, 255, 0, 255]
        ]  # 透明度波段不拉伸
    )
    # 在 GDAL 虚拟内存文件系统中创建 PNG
    gdal.Translate(
        str(tile_path),
        ds,
        options=trans_option
    )
    # 删除多余 xml 文件
    Path(f"{tile_path}.aux.xml").unlink(missing_ok=True)
    return FileResponse(tile_path)

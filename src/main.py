import datetime
from contextlib import asynccontextmanager
from pathlib import Path

import ee
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi_pagination import add_pagination

from src.api.data import image_router
from src.config import Config
from src.utils.db_init import init_database
from src.utils.utils import logging_init


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 全局配置
    cfg_path = Path("config/config.yaml")
    Config.read_cfg(cfg_path)

    # 日志初始化
    logging_init()

    # 建库建表
    await init_database()

    yield


app = FastAPI(lifespan=lifespan)

# 允许跨域访问（前端才能请求）
origins = [
    "http://localhost:5173"
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# 分页
add_pagination(app)  # important! add pagination to your app

# 路由
app.include_router(image_router)


# ee.Authenticate()
# ee.Initialize(project='root-welder-452302-r1')


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}


@app.get("/ee_date")
def ee_date():
    ee_date = ee.Date('2020-01-01')
    py_date = datetime.datetime.utcfromtimestamp(ee_date.getInfo()['value'] / 1000.0)
    py_date = datetime.datetime.utcnow()
    ee_date = ee.Date(py_date)

    # Load a Landsat image.
    img = ee.Image('LANDSAT/LT05/C02/T1_L2/LT05_034033_20000913').select([
        'SR_B4', 'SR_B3', 'SR_B2'
    ])

    # Print image object WITHOUT call to getInfo(); prints serialized request instructions.
    print(img)

    # Print image object WITH call to getInfo(); prints image metadata.
    print(img.getInfo())

    task = ee.batch.Export.image.toDrive(image=img,  # an ee.Image object.
                                         region=img.geometry(),  # an ee.Geometry object.
                                         description='mock_export',
                                         folder='gdrive_folder',
                                         fileNamePrefix='mock_export',
                                         # scale=1000,
                                         # crs='EPSG:4326'
                                         )
    task.start()
    return img.getInfo()


@app.get("/ee_map")
def get_landsat_map():
    img = ee.Image('LANDSAT/LC08/C02/T1_TOA/LC08_044034_20140318') \
        .select(['B4', 'B3', 'B2'])

    vis_params = {
        'min': 0.05,
        'max': 0.5,
        'gamma': 1.4
    }

    # Cloud API 正确方式
    map_dict = ee.data.getMapId({'image': img, 'vis_params': vis_params})
    tile_url = map_dict['tile_fetcher'].url_format

    print(tile_url)
    return {
        "tile_url": tile_url,
        "center": [37.0, -122.0],
        "zoom": 8
    }

# app.get("/api/rs_data")
# def get_rs_data():
#     # 模拟数据资源
#     RS_DATA = [
#         {"id": 1, "name": "Landsat 8"},
#         {"id": 2, "name": "Sentinel-2"},
#         {"id": 3, "name": "MODIS NDVI"},
#         {"id": 4, "name": "Dem Analysis"},
#     ]
#     return RS_DATA

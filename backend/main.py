from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from osgeo import gdal

from backend.config import Config
from backend.db import engine
from backend.model import Base
from backend.routers.image import image_router
from backend.routers.layer import layer_router
from backend.routers.tool import tool_router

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
    allow_headers=["*"],
)

app.include_router(image_router)
app.include_router(layer_router)
app.include_router(tool_router)

import asyncio
import sys

from pydantic import PostgresDsn
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker

# 规避windows系统异步不兼容问题
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# pydantic规范化
url = PostgresDsn.build(
    scheme="postgresql+psycopg",
    username="postgres",
    password="1111",
    host="localhost",
    port=5432,
    path="EarthSense",
)

engine = create_async_engine(
    str(url)
)

session_factory = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

Base = declarative_base()

from . import image

from pathlib import Path
from typing import Annotated

from fastapi import Depends, HTTPException
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker, Session

from backend.config import Config
from backend.model import Base

# 创建数据库引擎
engine = None

# session 的工厂函数
session_factory = sessionmaker()


def init_db():
    """
    将数据库初始化封装为函数，避免与配置导入冲突
    :return:
    """
    global engine, session_factory

    # 创建数据库文件
    Path(Config.args.db).touch(exist_ok=True)
    # 创建数据库引擎
    engine = create_engine(f"sqlite:///{Config.args.db}")
    # async_engine = create_async_engine('sqlite+aiosqlite:///backend/local_storage/async_earthsense.db', echo=True)
    # session 的工厂函数
    session_factory.configure(bind=engine)
    # 在数据库中创建表
    Base.metadata.create_all(engine)


def close_db():
    global engine

    if engine is not None:
        session_factory.configure(bind=None)
        engine.dispose()
        engine = None


# 创建 session 的依赖函数
def get_session():
    with session_factory() as session:
        try:
            yield session
            session.commit()
        except SQLAlchemyError:
            session.rollback()
            raise HTTPException(status_code=500, detail="数据库错误")
        except Exception:
            session.rollback()
            raise


# 依赖返回的 session 类型，简化类型注释代码
SessionDep = Annotated[Session, Depends(get_session)]

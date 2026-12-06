from typing import Annotated

from fastapi import Depends, HTTPException
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker, Session

from backend.config import Config

# 创建数据库引擎
engine = create_engine(f"sqlite:///{Config.args.db}", echo=True)
# async_engine = create_async_engine('sqlite+aiosqlite:///backend/local_storage/async_earthsense.db', echo=True)

# session 的工厂函数
session_factory = sessionmaker(engine)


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

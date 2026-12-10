import shutil
import tempfile
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, UploadFile, HTTPException, Depends
from fastapi.responses import FileResponse
from sqlalchemy import select

from backend.db import SessionDep
from backend.model import Image
from backend.schema import ImageRead, ImageDetail
from backend.services.image import check_image, convert_to_tiff, create_image

image_router = APIRouter(prefix="/images", tags=["images"])


@image_router.get("/{image_id}", response_model=ImageRead)
def get_image(session: SessionDep, image_id: str, download: bool = False):
    image = session.get(Image, image_id)
    if image is None:
        raise HTTPException(status_code=404, detail="未找到图像")
    if download:
        return FileResponse(image.storage_path, filename=image.filename)
    return image


ImageDep = Annotated[Image, Depends(get_image)]


@image_router.post("")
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


@image_router.delete("/{image_id}")
def delete_image(session: SessionDep, image: ImageDep):
    """
    会级联删除 layer、NDVI
    :param session:
    :param image:
    :return:
    """
    Path(image.storage_path).unlink(missing_ok=True)
    Path(image.thumbnail_path).unlink(missing_ok=True)
    session.delete(image)


@image_router.get("", response_model=list[ImageRead])
def get_image_list(session: SessionDep):
    result = session.execute(select(Image))
    images = result.scalars().all()
    return images


@image_router.get("/detail/{image_id}", response_model=ImageDetail)
def get_image_detail(image: ImageDep):
    return image


@image_router.get("/{image_id}/thumbnail/")
def get_thumbnail(image: ImageDep):
    return FileResponse(image.thumbnail_path)

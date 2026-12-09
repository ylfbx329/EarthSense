import uuid

from fastapi import APIRouter

from backend.db import SessionDep
from backend.model import NDVI
from backend.routers.image import get_image
from backend.schema import NDVICreate
from backend.services.tool import create_ndvi_image

tool_router = APIRouter(prefix="/tool")


@tool_router.post("/ndvi")
def ndvi(session: SessionDep, setting: NDVICreate):
    red_image = get_image(session, setting.red_image_id)
    nir_image = get_image(session, setting.nir_image_id)
    image = create_ndvi_image(setting, red_image, nir_image)
    session.add(image)
    ndvi = NDVI(id=str(uuid.uuid4()), image_id=image.id, red=setting.red, nir=setting.nir, red_image_id=red_image.id, nir_image_id=nir_image.id)
    session.add(ndvi)

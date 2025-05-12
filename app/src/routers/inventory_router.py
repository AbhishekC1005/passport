from http.client import HTTPException

from fastapi import APIRouter, File, UploadFile
from llm.inventory_processor import InventoryProcessor
from model.inventory_extract import ImageDescription
import os
from loguru import logger
from model.inventory_request import InventoryRequest
from routers.gas_certificate_router import s3

router = APIRouter(prefix="/api/v1/inventory")
inventory_processor = InventoryProcessor()

@router.post("/process-file/", tags=["image_description"])
async def process_image(file: UploadFile = File(...)) -> ImageDescription:
    allowed_extensions = [".png", ".jpg", ".jpeg"]
    file_extension = os.path.splitext(file.filename)[1].lower()
    
    if file_extension not in allowed_extensions:
            raise ValueError("Invalid file type. Only PNG and JPEG files are allowed.")
        
    contents: bytes = await file.read()
    image_result = inventory_processor.image_processing_from_bytes(contents)
    return image_result


@router.post("/process", tags=["image_description"])
async def process_image(request: InventoryRequest) -> ImageDescription:
    logger.info(request.model_dump())
    url: str = request.getUrl()
    logger.info("URL: " + url)
    bucket_name = "tenancy-passport-gallery"
    try:
        response = s3.get_object(Bucket=bucket_name, Key=url)
        contents: bytes = response['Body'].read()

        image_result = inventory_processor.image_processing_from_bytes(contents)
        return image_result

    except Exception as e:
        raise HTTPException(e)

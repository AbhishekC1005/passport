from http.client import HTTPException

from fastapi import APIRouter
from llm.image_description_processor import ImageDescriptionProcessor
from model.Image_request import ImageRequest
from loguru import logger
from routers.gas_certificate_router import s3

router = APIRouter(prefix="/api/v1/describe-image")
image_processor = ImageDescriptionProcessor()

@router.post("")
async def process_image_from_s3(
        request: ImageRequest
):
    logger.info(request.model_dump())
    url: str = request.getUrl()
    logger.info("URL: " + url)
    bucket_name = "tenancy-passport-gallery"
    try:
        response = s3.get_object(Bucket=bucket_name, Key=url)
        contents: bytes = response['Body'].read()

        image_result = image_processor.image_processing_from_bytes(contents, request.getCategory())

        logger.info(image_result.title)
        logger.info(image_result.description)

        return image_result

    except Exception as e:
        raise HTTPException(e)


from fastapi import APIRouter, File, UploadFile, Form
from llm.image_description_processor import ImageDescriptionProcessor
from model.image_title_and_description import ImageTitleAndDescription
from loguru import logger
import os

router = APIRouter(prefix="/api/v1/describe-image")
image_processor = ImageDescriptionProcessor()


@router.post("", tags=["image_description"])
async def process_image(type: str = Form(), file: UploadFile = File(...)) -> ImageTitleAndDescription:
    allowed_extensions = [".png", ".jpg", ".jpeg"]
    file_extension = os.path.splitext(file.filename)[1].lower()

    if file_extension not in allowed_extensions:
        raise ValueError("Invalid file type. Only PNG and JPEG files are allowed.")

    contents: bytes = await file.read()
    image_result = image_processor.image_processing_from_bytes(contents, type)
    return image_result



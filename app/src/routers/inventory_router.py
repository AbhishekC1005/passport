from fastapi import APIRouter, File, UploadFile
from llm.inventory_processor import ImageDescriptionProcessor
from model.inventory_extract import ImageDescription
import os

router = APIRouter(prefix="/api/v1/inventory")
image_description_processor = ImageDescriptionProcessor()

@router.post("/process/", tags=["image_description"])
async def process_image(file: UploadFile = File(...)) -> ImageDescription:
    allowed_extensions = [".png", ".jpg", ".jpeg"]
    file_extension = os.path.splitext(file.filename)[1].lower()
    
    if file_extension not in allowed_extensions:
            raise ValueError("Invalid file type. Only PNG and JPEG files are allowed.")
        
    contents: bytes = await file.read()
    image_result = image_description_processor.image_processing_from_bytes(contents)
    return image_result

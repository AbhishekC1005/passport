from http.client import HTTPException
from fastapi.responses import JSONResponse
from fastapi import APIRouter, File, UploadFile
from llm.inventory_processor import InventoryProcessor
from model.inventory_extract import ImageDescription
import os
from loguru import logger
from model.inventory_request import InventoryRequest
from processing.video_processing import VideoAnalyzer
from routers.gas_certificate_router import s3
import tempfile
import aiofiles
from typing import Dict


router = APIRouter(prefix="/api/v1/inventory")
inventory_processor = InventoryProcessor()
analyzer = VideoAnalyzer()

@router.post("/process-file/", tags=["image_description"])
async def process_image(file: UploadFile = File(...)) -> ImageDescription:
    allowed_extensions = [".png", ".jpg", ".jpeg"]
    file_extension = os.path.splitext(file.filename)[1].lower()
    
    if file_extension not in allowed_extensions:
            raise HTTPException(status_code=400, detail="Invalid file type. Only PNG and JPEG files are allowed.")
        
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


@router.post("/process-video")
async def process_video(video_file: UploadFile):

    if not video_file.filename.lower().endswith('.mp4'):
        raise HTTPException(status_code=400, detail="Invalid file type. Only MP4 files are allowed.")

    try:
        # Create a temporary file to store the uploaded video
        temp_file_fd, temp_file_path = tempfile.mkstemp(suffix='.mp4')

        try:
            # Close the file descriptor since we'll use aiofiles
            os.close(temp_file_fd)

            # Read content from uploaded file
            content = await video_file.read()

            # Write to temporary file asynchronously
            async with aiofiles.open(temp_file_path, 'wb') as temp_file:
                await temp_file.write(content)
                await temp_file.flush()

            inventory_items: Dict = analyzer.analyze_video(temp_file.name)

            os.unlink(temp_file_path)

            return JSONResponse(content=inventory_items)

        except Exception as e:
            # Clean up the temporary file if an error occurs
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
            raise

    except Exception as e:
        # Handle any errors
        print(f"Error processing video file: {e}")
        raise

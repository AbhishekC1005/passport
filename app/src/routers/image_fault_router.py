from loguru import logger

from fastapi import APIRouter, Depends, File, UploadFile

from llm.image_fault_processor import ImageFaultProcessor
from llm.tp_openai import TpOpenAI
from model.image_fault import ImageFault
import os
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


router = APIRouter(prefix="/api/v1/image_fault")
image_fault_processor = ImageFaultProcessor()
security = HTTPBearer()

@router.post("/process/", tags=["fault"])
async def process_passport(file: UploadFile = File(...),
    credentials: HTTPAuthorizationCredentials = Depends(security),) -> ImageFault:
    allowed_extensions = [".pdf", ".png", ".jpg", ".jpeg"]
    file_extension = os.path.splitext(file.filename)[1].lower()

    if file_extension not in allowed_extensions:
        raise ValueError("Invalid file type. Only PDF, PNG, and JPEG files are allowed.")

    contents: bytes = await file.read()
    fault_result = image_fault_processor.image_fault_processing_from_bytes(contents, "upright")
    return fault_result

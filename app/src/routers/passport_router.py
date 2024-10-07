from fastapi import APIRouter, File, UploadFile
from llm.tp_openai import TpOpenAI
from model.passport_extract import PassportExtract
import os

router = APIRouter(prefix="/passport")

@router.post("/process/", tags=["passport"])
async def process_passport(file: UploadFile = File(...)) -> PassportExtract:
    allowed_extensions = [".pdf", ".png", ".jpg", ".jpeg"]
    file_extension = os.path.splitext(file.filename)[1].lower()
    
    if file_extension not in allowed_extensions:
        raise ValueError("Invalid file type. Only PDF, PNG, and JPEG files are allowed.")
    
    contents = await file.read()
    tp_openai = TpOpenAI()
    passport_result = tp_openai.passport_processing(contents)
    return passport_result

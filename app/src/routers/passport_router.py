from http.client import HTTPException

from loguru import logger

from fastapi import APIRouter, File, UploadFile, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from llm.passport_processor import PassportProcessor
from llm.tp_openai import TpOpenAI
from model.certificate_request import CertificateRequest
from model.passport_extract import PassportExtract
import os

from model.passport_request import PassportRequest
from routers.gas_certificate_router import s3

router = APIRouter(prefix="/api/v1/passport")
passport_processor = PassportProcessor()
security = HTTPBearer()


@router.post("/process/image", tags=["passport"])
async def process_passport(
    file: UploadFile = File(...),
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> PassportExtract:
    allowed_extensions = [".png", ".jpg", ".jpeg"]
    file_extension = os.path.splitext(file.filename)[1].lower()

    if file_extension not in allowed_extensions:
        raise ValueError("Invalid file type. Only PDF, PNG, and JPEG files are allowed.")

    contents: bytes = await file.read()
    passport_result = passport_processor.passport_processing_from_bytes(contents, "upright")
    if passport_result.orientation == "upright":
        return passport_result
    else:
        logger.info(passport_result.orientation)
        passport_result = passport_processor.passport_processing_from_bytes(contents, passport_result.orientation)
        return passport_result


@router.post("/process")
async def process_passport_from_s3(
        request: PassportRequest
):
    logger.info(request.model_dump())
    url: str = request.getUrl()
    logger.info("URL: " + url)
    bucket_name = "tenancy-passport-gallery"
    try:
        response = s3.get_object(Bucket=bucket_name, Key=url)
        contents: bytes = response['Body'].read()

        passport_extract = passport_processor.passport_processing_from_bytes(contents)
        return passport_extract

    except Exception as e:
        raise HTTPException(e)

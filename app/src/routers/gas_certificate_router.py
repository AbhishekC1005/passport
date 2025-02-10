from http.client import HTTPException

from loguru import logger

from fastapi import APIRouter, File, UploadFile, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from llm.gas_certificate_processor import GasCertificateProcessor
from llm.tp_openai import TpOpenAI
from model.gas_certificate_extract import GasCertificateExtract
from model.certificate_request import CertificateRequest
import os
import boto3

router = APIRouter(prefix="/api/v1/gas")
gas_certificate_processor = GasCertificateProcessor()
security = HTTPBearer()
s3 = boto3.client('s3')


# @router.post("/process", tags=["gas"])
# async def process_gas_certificate_from_pdf(
#     file: UploadFile = File(...)
# ) -> GasCertificateExtract:
#     file_extension = os.path.splitext(file.filename)[1].lower()
#     logger.info(file_extension)
#     if file_extension != ".pdf":
#         raise ValueError("Invalid file type. Only PDF files are allowed.")
#
#     contents: bytes = await file.read()
#
#     gas_results = gas_certificate_processor.gas_certificate_processing_from_pdf(contents)
#     return gas_results

@router.post("/process")
async def process_gas_certificate_from_s3(
        request: CertificateRequest
):
    logger.info(request.model_dump())
    url: str = request.getUrl()
    logger.info("URL: " + url)
    bucket_name = "tenancy-passport-gallery"
    try:
        response = s3.get_object(Bucket=bucket_name, Key=url)
        contents: bytes = response['Body'].read()

        gas_results = gas_certificate_processor.gas_certificate_processing_from_pdf(contents)
        return gas_results

    except Exception as e:
        raise HTTPException(e)

    # extract = GasCertificateExtract()
    # return extract


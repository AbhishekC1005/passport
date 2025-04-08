from http.client import HTTPException

from loguru import logger

from fastapi import APIRouter
from fastapi.security import HTTPBearer

from llm.electric_certificate_processor import ElectricCertificateProcessor
from model.certificate_request import CertificateRequest
import boto3

router = APIRouter(prefix="/api/v1/electric")
electric_certificate_processor = ElectricCertificateProcessor()
security = HTTPBearer()
s3 = boto3.client('s3')

@router.post("/process")
async def process_electric_certificate_from_s3(
        request: CertificateRequest
):
    logger.info(request.model_dump())
    url: str = request.getUrl()
    logger.info("URL: " + url)
    bucket_name = "tenancy-passport-gallery"
    try:
        response = s3.get_object(Bucket=bucket_name, Key=url)
        contents: bytes = response['Body'].read()

        gas_results = electric_certificate_processor.electric_certificate_processing_from_pdf(contents)
        return gas_results

    except Exception as e:
        raise HTTPException(e)


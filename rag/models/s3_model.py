import boto3
import io
from typing import List, Dict, Any, Optional
from PyPDF2 import PdfReader
import logging
from config import Config
from models.document_model import PDFFile
from botocore.exceptions import ClientError, NoCredentialsError

logger = logging.getLogger(__name__)

class S3Model:
    """Model for S3 operations"""
    
    def __init__(self):
        self.bucket_name = Config.S3_BUCKET_NAME
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=Config.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=Config.AWS_SECRET_ACCESS_KEY,
            region_name=Config.AWS_REGION
        )
        logger.info(f"🔗 S3 client initialized for bucket: {self.bucket_name}")
    
    def list_pdf_files(self, property_id: Optional[str] = None) -> List[PDFFile]:
        """List all PDF files in the S3 bucket, optionally filtered by property_id"""
        try:
            logger.info(f"Listing PDF files from S3 bucket: {self.bucket_name}")
            
            # Set prefix based on property_id
            prefix = f"{property_id}/" if property_id else ""
            logger.info(f"Using prefix: {prefix}")
            
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix
            )
            
            pdf_files = []
            if 'Contents' in response:
                for obj in response['Contents']:
                    if obj['Key'].lower().endswith('.pdf'):
                        pdf_file = PDFFile(
                            key=obj['Key'],
                            size=obj['Size'],
                            last_modified=obj['LastModified']
                        )
                        pdf_files.append(pdf_file)
                        logger.debug(f"Found PDF: {obj['Key']} ({obj['Size']} bytes)")
            
            logger.info(f"Found {len(pdf_files)} PDF files in S3 bucket with prefix '{prefix}'")
            return pdf_files
            
        except NoCredentialsError:
            logger.error("AWS credentials not found. Please check your AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY")
            raise
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'NoSuchBucket':
                logger.error(f"S3 bucket '{self.bucket_name}' does not exist")
            elif error_code == 'AccessDenied':
                logger.error(f"Access denied to S3 bucket '{self.bucket_name}'. Check your permissions")
            else:
                logger.error(f"S3 error: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error listing PDF files: {str(e)}")
            raise
    
    def list_pdf_files_by_property(self, property_id: str, input_file: Optional[str] = None) -> List[PDFFile]:
        """List PDF files for a specific property_id, optionally filtered by input_file"""
        try:
            logger.info(f"Listing PDF files for property_id: {property_id}")
            
            # Set prefix for property_id
            prefix = f"{property_id}/"
            
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix
            )
            
            pdf_files = []
            if 'Contents' in response:
                for obj in response['Contents']:
                    if obj['Key'].lower().endswith('.pdf'):
                        # If input_file is specified, filter by it
                        if input_file:
                            if input_file.lower() in obj['Key'].lower():
                                pdf_file = PDFFile(
                                    key=obj['Key'],
                                    size=obj['Size'],
                                    last_modified=obj['LastModified']
                                )
                                pdf_files.append(pdf_file)
                                logger.debug(f"Found matching PDF: {obj['Key']} ({obj['Size']} bytes)")
                        else:
                            # Return all PDF files for the property_id
                            pdf_file = PDFFile(
                                key=obj['Key'],
                                size=obj['Size'],
                                last_modified=obj['LastModified']
                            )
                            pdf_files.append(pdf_file)
                            logger.debug(f"Found PDF: {obj['Key']} ({obj['Size']} bytes)")
            
            logger.info(f"Found {len(pdf_files)} PDF files for property_id '{property_id}'")
            return pdf_files
            
        except NoCredentialsError:
            logger.error("AWS credentials not found. Please check your AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY")
            raise
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'NoSuchBucket':
                logger.error(f"S3 bucket '{self.bucket_name}' does not exist")
            elif error_code == 'AccessDenied':
                logger.error(f"Access denied to S3 bucket '{self.bucket_name}'. Check your permissions")
            else:
                logger.error(f"S3 error: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error listing PDF files for property_id {property_id}: {str(e)}")
            raise
    
    def read_pdf_content(self, file_key: str) -> str:
        """Read PDF content from S3"""
        try:
            logger.info(f"Reading PDF content from S3: {file_key}")
            
            # Get the PDF object from S3
            response = self.s3_client.get_object(
                Bucket=self.bucket_name,
                Key=file_key
            )
            
            pdf_content = response['Body'].read()
            logger.info(f"Successfully read {len(pdf_content)} bytes from {file_key}")
            
            # Extract text from PDF
            import PyPDF2
            import io
            
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(pdf_content))
            text_content = ""
            page_info = []
            
            for page_num, page in enumerate(pdf_reader.pages):
                page_text = page.extract_text()
                # Split page text into paragraphs
                paragraphs = [p.strip() for p in page_text.split('\n\n') if p.strip()]
                
                page_info.append({
                    'page_number': page_num + 1,
                    'paragraphs': paragraphs,
                    'text': page_text
                })
                
                text_content += f"\n--- Page {page_num + 1} ---\n{page_text}\n"
            
            logger.info(f"Extracted {len(text_content)} characters from {file_key} ({len(pdf_reader.pages)} pages)")
            return text_content, page_info
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'NoSuchKey':
                logger.error(f"PDF file '{file_key}' not found in S3 bucket")
            else:
                logger.error(f"S3 error reading {file_key}: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error reading PDF content from {file_key}: {str(e)}")
            raise
    
    def get_file_metadata(self, file_key: str) -> PDFFile:
        """Get metadata for a specific file in S3"""
        try:
            response = self.s3_client.head_object(
                Bucket=self.bucket_name,
                Key=file_key
            )
            
            return PDFFile(
                key=file_key,
                size=response['ContentLength'],
                last_modified=response['LastModified'],
                content_type=response.get('ContentType', ''),
                etag=response.get('ETag', '')
            )
        except Exception as e:
            logger.error(f"Error getting file metadata from S3: {str(e)}")
            raise
    
    def get_bucket_info(self) -> dict:
        """Get information about the S3 bucket"""
        try:
            logger.info(f"Getting bucket information for: {self.bucket_name}")
            
            # Get bucket location
            location = self.s3_client.get_bucket_location(Bucket=self.bucket_name)
            
            # Get bucket versioning
            try:
                versioning = self.s3_client.get_bucket_versioning(Bucket=self.bucket_name)
                versioning_status = versioning.get('Status', 'NotEnabled')
            except:
                versioning_status = 'NotEnabled'
            
            # Count total objects
            response = self.s3_client.list_objects_v2(Bucket=self.bucket_name)
            total_objects = len(response.get('Contents', []))
            
            # Count PDF files
            pdf_count = 0
            total_size = 0
            if 'Contents' in response:
                for obj in response['Contents']:
                    if obj['Key'].lower().endswith('.pdf'):
                        pdf_count += 1
                    total_size += obj['Size']
            
            bucket_info = {
                'name': self.bucket_name,
                'region': location.get('LocationConstraint', 'us-east-1'),
                'versioning': versioning_status,
                'total_objects': total_objects,
                'pdf_files': pdf_count,
                'total_size_bytes': total_size,
                'total_size_mb': round(total_size / (1024 * 1024), 2)
            }
            
            logger.info(f"Bucket info: {pdf_count} PDF files, {total_objects} total objects, {bucket_info['total_size_mb']} MB")
            return bucket_info
            
        except Exception as e:
            logger.error(f"Error getting bucket information: {str(e)}")
            raise
    
    def test_connection(self) -> bool:
        """Test S3 connection and bucket access"""
        try:
            logger.info(f"Testing S3 connection to bucket: {self.bucket_name}")
            
            # Test bucket access
            self.s3_client.head_bucket(Bucket=self.bucket_name)
            logger.info("S3 connection successful!")
            return True
            
        except Exception as e:
            logger.error(f"S3 connection failed: {str(e)}")
            return False 
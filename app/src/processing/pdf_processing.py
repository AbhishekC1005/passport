from http.client import HTTPException
from loguru import logger
from pypdf import PdfReader
from io import BytesIO


class PdfProcessing:
    def extract_text_from_pdf(self, contents: bytes):
        try:
            pdf_file = BytesIO(contents)
            reader = PdfReader(pdf_file)
            text = "\n".join(page.extract_text() for page in reader.pages if page.extract_text())
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")


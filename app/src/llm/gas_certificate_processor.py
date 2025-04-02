import base64
from pathlib import Path
from config import tp_config
from model.gas_certificate_extract import GasCertificateExtract
from prompt.gas_certificate_helper import GasCertificateHelper
from prompt.prompt_helper import PromptHelper
from .tp_openai import TpOpenAI
from processing.image_processing import ImageProcessing
from processing.pdf_processing import PdfProcessing
from store.gas_cert_store import GasCertStore
from loguru import logger

class GasCertificateProcessor:

    def __init__(self):
        self.prompt_helper = PromptHelper()
        tp_openai = TpOpenAI()
        self.client = tp_openai.get_openai_client()

    def _process_gas_certificate(self, base64_image_data: str) -> GasCertificateExtract:
        gas_certificate_helper = GasCertificateHelper()

        messages = [
            {"role": "system", "content": gas_certificate_helper.get_gas_certificate_processing_prompt()},
            {"role": "system", "content": self.prompt_helper.get_sys_guard()},
            {"role": "user", "content": [{"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image_data}"}}]}
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format=GasCertificateExtract
        )
        return completion.choices[0].message.parsed

    def _process_gas_certificate_from_text(self, text: str) -> GasCertificateExtract:
        gas_certificate_helper = GasCertificateHelper()

        messages = [
            {"role": "system", "content": gas_certificate_helper.get_gas_certificate_processing_prompt_from_text()},
            {"role": "system", "content": self.prompt_helper.get_sys_guard()},
            {"role": "user", "content": text}
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format=GasCertificateExtract
        )

        logger.info(completion.choices[0].message.parsed)
        
        return completion.choices[0].message.parsed

    def gas_certificate_processing(self, file_name: str) -> GasCertificateExtract:
        image_file = Path(__file__).parent.parent / file_name
        image_processing = ImageProcessing()
        base64_image_data = image_processing.process_image(image_file)
        return self._process_gas_certificate(base64_image_data)

    def gas_certificate_processing_from_bytes(self, file_bytes: bytes, orientation) -> GasCertificateExtract:
        # base64_image_data = base64.b64encode(file_bytes).decode('utf-8')
        image_processing = ImageProcessing()
        base64_image_data = image_processing.process_image_from_bytes(file_bytes, orientation)
        return self._process_gas_certificate(base64_image_data)

    def gas_certificate_processing_from_pdf(self, contents: bytes):
        pdf_processing = PdfProcessing()
        extracted_text = pdf_processing.extract_text_from_pdf(contents)
        gas_cert_extract = self._process_gas_certificate_from_text(extracted_text)
        # gas_cert_store = GasCertStore()
        # gas_cert_store.insert_gas_certificate(gas_cert_extract)
        return gas_cert_extract


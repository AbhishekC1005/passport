from config import tp_config
from llm.tp_openai import TpOpenAI
from model.electric_certificate_extract import ElectricCertificateExtract
from processing.pdf_processing import PdfProcessing
from prompt.electric_certificate_helper import ElectricCertificateHelper
from prompt.prompt_helper import PromptHelper
from loguru import logger


class ElectricCertificateProcessor:

    def __init__(self):
        self.prompt_helper = PromptHelper()
        tp_openai = TpOpenAI()
        self.client = tp_openai.get_openai_client()

    def _process_electric_certificate_from_text(self, text: str) -> ElectricCertificateExtract:
        electric_certificate_helper = ElectricCertificateHelper()

        messages = [
            {"role": "system", "content": electric_certificate_helper.get_electric_certificate_processing_prompt_from_text()},
            {"role": "system", "content": self.prompt_helper.get_sys_guard()},
            {"role": "user", "content": text}
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format=ElectricCertificateExtract
        )

        logger.info(completion.choices[0].message.parsed)

        return completion.choices[0].message.parsed

    def electric_certificate_processing_from_pdf(self, contents: bytes):
        pdf_processing = PdfProcessing()
        extracted_text = pdf_processing.extract_text_from_pdf(contents)
        electric_cert_extract = self._process_electric_certificate_from_text(extracted_text)
        return electric_cert_extract

import base64
from pathlib import Path
from config import tp_config
from model.passport_extract import PassportExtract
from prompt.passport_helper import PassportHelper
from prompt.prompt_helper import PromptHelper
from .tp_openai import TpOpenAI
from processing.image_processing import ImageProcessing

class PassportProcessor:

    def __init__(self):
        self.prompt_helper = PromptHelper()
        tp_openai = TpOpenAI()
        self.client = tp_openai.get_openai_client()

    def _process_passport(self, base64_image_data: str) -> PassportExtract:
        passport_helper = PassportHelper()

        messages = [
            {"role": "system", "content": passport_helper.get_passport_processing_prompt()},
            {"role": "system", "content": self.prompt_helper.get_sys_guard()},
            {"role": "user", "content": [{"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image_data}"}}]}
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format=PassportExtract
        )
        return completion.choices[0].message.parsed

    def passport_processing(self, file_name: str) -> PassportExtract:
        image_file = Path(__file__).parent.parent / file_name
        image_processing = ImageProcessing()
        base64_image_data = image_processing.process_image(image_file)
        return self._process_passport(base64_image_data)

    def passport_processing_from_bytes(self, file_bytes: bytes, orientation="upright") -> PassportExtract:
        # base64_image_data = base64.b64encode(file_bytes).decode('utf-8')
        image_processing = ImageProcessing()
        base64_image_data = image_processing.process_image_from_bytes(file_bytes, orientation)
        return self._process_passport(base64_image_data)
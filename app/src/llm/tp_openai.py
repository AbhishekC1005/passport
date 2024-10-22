import base64
from pathlib import Path

from loguru import logger
from openai import OpenAI

from app.src.prompt.prompt_helper import PromptHelper
from config import tp_config
from model.passport_extract import PassportExtract
from model.sentiment_extract import SentimentExtract

class TpOpenAI:

    def get_openai_client(self):
        client = OpenAI(
            api_key=tp_config["OPENAI"]["API_KEY"],
        )
        return client

    def _process_passport(self, base64_image_data: str) -> PassportExtract:
        client = self.get_openai_client()
        prompt_helper = PromptHelper()

        messages = [
            {"role": "system", "content": prompt_helper.get_passport_processing_prompt()},
            {"role": "system", "content": prompt_helper.get_sys_guard()},
            {"role": "user", "content": [{"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image_data}"}}]}
        ]

        completion = client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format=PassportExtract
        )
        return completion.choices[0].message.parsed

    def passport_processing(self, file_name: str) -> PassportExtract:
        image_file = Path(__file__).parent.parent / file_name
        with image_file.open("rb") as file:
            base64_image_data = base64.b64encode(file.read()).decode('utf-8')
        return self._process_passport(base64_image_data)

    def passport_processing_from_bytes(self, file_bytes: bytes) -> PassportExtract:
        base64_image_data = base64.b64encode(file_bytes).decode('utf-8')
        return self._process_passport(base64_image_data)


    def sentiment_processing(self, text: str) -> SentimentExtract:
        client = self.get_openai_client()
        prompt_helper = PromptHelper()

        messages = [
            {"role": "system", "content": prompt_helper.get_classification_prompt()},
            {"role": "system", "content": prompt_helper.get_sys_guard()},
            {"role": "user", "content": text}
        ]

        completion = client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format = SentimentExtract
        )

        return completion.choices[0].message.parsed
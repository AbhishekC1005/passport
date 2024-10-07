import base64
from pathlib import Path

from loguru import logger
from openai import OpenAI

from app.src.prompt.prompt_helper import PromptHelper
from config import tp_config
from model.passport_extract import PassportExtract
from model.sentiment_extract import ClassificationExtract, SentimentExtract


class TpOpenAI:

    def get_openai_client(self):
        client = OpenAI(
            api_key=tp_config["OPENAI"]["API_KEY"],
        )
        return client

    def passport_processing(self, file_name: str) -> PassportExtract:
        client = self.get_openai_client()
        prompt_helper = PromptHelper()

        # Load the image file and convert it to a base64 string
        image_file = Path(__file__).parent.parent / file_name
        with image_file.open("rb") as file:
            base64_image_data = base64.b64encode(file.read()).decode('utf-8')

        # Create the messages with the specified format
        messages = [
            {"role": "system", "content": prompt_helper.get_passport_processing_prompt()},
            {"role": "user", "content": [ { "type": "image_url", "image_url": { "url": f"data:image/jpeg;base64,{base64_image_data}" }} ]            }
        ]

        # Assuming multi-modal input is supported, add a 'data' field for non-textual input
        completion = client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format = PassportExtract
        )
        return completion.choices[0].message.parsed


    def sentiment_processing(self, text: str) -> SentimentExtract:
        client = self.get_openai_client()
        prompt_helper = PromptHelper()

        messages = [
            {"role": "system", "content": prompt_helper.get_classification_prompt()},
            {"role": "user", "content": text}
        ]

        completion = client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format = SentimentExtract
        )

        return completion.choices[0].message.parsed
import base64
from pathlib import Path
from config import tp_config
from model.image_title_and_description import ImageTitleAndDescription
from prompt.inventory_helper import ImageDescriptionHelper
from prompt.prompt_helper import PromptHelper
from .tp_openai import TpOpenAI


class ImageDescriptionProcessor:

    def __init__(self):
        self.prompt_helper = PromptHelper()
        tp_openai = TpOpenAI()
        self.client = tp_openai.get_openai_client()

    def _generate_title_and_description(self, base64_image_data: str, type: str) -> ImageTitleAndDescription:
        image_description_helper = ImageDescriptionHelper()

        messages = [
            {"role": "system", "content": image_description_helper.get_image_description_prompt(type)},
            {"role": "system", "content": self.prompt_helper.get_sys_guard()},
            {"role": "user",
             "content": [{"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image_data}"}}]}
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format=ImageTitleAndDescription
        )
        return completion.choices[0].message.parsed

    def image_processing_from_bytes(self, file_bytes: bytes, type: str) -> ImageTitleAndDescription:
        base64_image_data = base64.b64encode(file_bytes).decode('utf-8')
        return self._generate_title_and_description(base64_image_data, type)



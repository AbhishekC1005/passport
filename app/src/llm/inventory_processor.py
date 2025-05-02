import base64
from pathlib import Path
from config import tp_config
from model.inventory_extract import ImageDescription
from prompt.inventory_helper import ImageDescriptionHelper
from prompt.prompt_helper import PromptHelper
from .tp_openai import TpOpenAI


class InventoryProcessor:

    def __init__(self):
        self.prompt_helper = PromptHelper()
        tp_openai = TpOpenAI()
        self.client = tp_openai.get_openai_client()

    def _process_inventory_image(self, base64_image_data: str) -> ImageDescription:
        image_description_helper = ImageDescriptionHelper()

        messages = [
            {"role": "system", "content": image_description_helper.get_inventory_prompt()},
            {"role": "system", "content": self.prompt_helper.get_sys_guard()},
            {"role": "user", "content": [{"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image_data}"}}]}
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format=ImageDescription
        )
        return completion.choices[0].message.parsed

    def image_processing(self, file_name: str) -> ImageDescription:
        image_file = Path(__file__).parent.parent / "test_images" / file_name
        with image_file.open("rb") as file:
            base64_image_data = base64.b64encode(file.read()).decode('utf-8')
        return self._process_inventory_image(base64_image_data)

    def image_processing_from_bytes(self, file_bytes: bytes) -> ImageDescription:
        base64_image_data = base64.b64encode(file_bytes).decode('utf-8')
        return self._process_inventory_image(base64_image_data)

import base64
from pathlib import Path
from config import tp_config
from model.image_fault import ImageFault
from prompt.image_fault_helper import ImageFaultHelper
from prompt.prompt_helper import PromptHelper
from .tp_openai import TpOpenAI
from processing.image_processing import ImageProcessing


class ImageFaultProcessor:

    def __init__(self):
        self.prompt_helper = PromptHelper()
        tp_openai = TpOpenAI()
        self.client = tp_openai.get_openai_client()

    def _process_image_fault(self, base64_image_data: str) -> ImageFault:
        passport_helper = ImageFaultHelper()

        messages = [
            {"role": "system", "content": passport_helper.get_image_fault_processing_prompt()},
            {"role": "system", "content": self.prompt_helper.get_sys_guard()},
            {"role": "user",
             "content": [{"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image_data}"}}]}
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format=ImageFault
        )
        return completion.choices[0].message.parsed

    def image_fault_processing(self, file_name: str) -> ImageFault:
        image_file = Path(__file__).parent.parent / file_name
        base64_image_data = ImageProcessing.process_image(image_file)
        return self._process_image_fault(base64_image_data)

    def image_fault_processing_from_bytes(self, file_bytes: bytes, orientation) -> ImageFault:
        # base64_image_data = base64.b64encode(file_bytes).decode('utf-8')
        base64_image_data = ImageProcessing.process_image_from_bytes(file_bytes, orientation)
        return self._process_image_fault(base64_image_data)

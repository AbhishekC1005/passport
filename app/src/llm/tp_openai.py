from openai import OpenAI
from app.src.prompt.prompt_helper import PromptHelper
from config import tp_config

class TpOpenAI:

    def __init__(self):
        self.prompt_helper = PromptHelper()

    def get_openai_client(self):
        client = OpenAI(
            api_key=tp_config["OPENAI"]["API_KEY"],
        )
        return client


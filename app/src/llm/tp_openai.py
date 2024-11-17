from openai import OpenAI
from prompt.prompt_helper import PromptHelper
from config import vaulted_config


class TpOpenAI:

    def __init__(self):
        self.prompt_helper = PromptHelper()

    def get_openai_client(self):
        client = OpenAI(
            api_key=vaulted_config["TP-SM-PS-OPENAI"],
        )
        return client


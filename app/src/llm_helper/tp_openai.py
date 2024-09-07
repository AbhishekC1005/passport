from openai import OpenAI
from config import tp_config

class TpOpenAI:

    def get_openai_client(self):
        client = OpenAI(
            api_key=tp_config["OPENAI"]["API_KEY"],
        )
        return client


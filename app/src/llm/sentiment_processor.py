from config import tp_config
from model.sentiment_extract import SentimentExtract
from prompt.prompt_helper import PromptHelper
from prompt.sentiment_helper import SentimentHelper
from .tp_openai import TpOpenAI
from loguru import logger

class SentimentProcessor:
    def __init__(self):
        self.prompt_helper = PromptHelper()
        tp_openai = TpOpenAI()
        self.client = tp_openai.get_openai_client()

    def sentiment_processing(self, text: str) -> SentimentExtract:
        sentiment_helper = SentimentHelper()
        try:
            messages = [
                {"role": "system", "content": sentiment_helper.get_sentiment_classification_prompt()},
                {"role": "system", "content": self.prompt_helper .get_sys_guard()},
                {"role": "user", "content": text}
            ]

            completion = self.client.beta.chat.completions.parse(
                model=tp_config["OPENAI"]["MODEL"],
                messages=messages,
                response_format = SentimentExtract
            )

            logger.debug(f"Completion: {completion.choices[0].message}")
            return completion.choices[0].message.parsed

        except Exception as e:
            logger.error(f"Error processing sentiment: {e}")
            raise e

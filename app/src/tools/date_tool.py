import datetime

from config import tp_config
from llm.tp_openai import TpOpenAI
from loguru import logger
from pydantic import BaseModel


class DateResponse(BaseModel):
    date: str


class DateTool:

    def __init__(self):
        tp_openai = TpOpenAI()
        self.client = tp_openai.get_openai_client()

    def get_prompt(self):
        sys_prompt = f"""
        You are an assistant that specializes in converting relative dates to exact calendar dates.
        Today's date is: {datetime.date.today()}

Given a user input about time, like "yesterday", "three days ago", "last week", "today", etc., you must compute the exact date in DD/MM/YYYY format.

Respond ONLY with the final date in DD/MM/YYYY format. No extra text.


        """

        return sys_prompt

    def map_relative_to_date(self, relative_date: str):
        logger.info("Called date tool")
        messages = [
            {"role": "system", "content": self.get_prompt()},
            {"role": "user", "content": relative_date}
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format=DateResponse
        )

        resolved_date = completion.choices[0].message.parsed
        logger.info(f"Extracted date {resolved_date}")

        return resolved_date.date

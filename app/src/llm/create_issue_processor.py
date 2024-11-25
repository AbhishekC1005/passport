import random
from datetime import datetime

from config import tp_config
from model.address_response import AddressResponse
from model.issue_dates import IssueDates
from model.sentiment_extract import SentimentExtract
from prompt.create_issue_helper import CreateIssueHelper
from prompt.prompt_helper import PromptHelper
from prompt.sentiment_helper import SentimentHelper
from .tp_openai import TpOpenAI
from database.tp_mongodb import TpMongoDB
from loguru import logger
from model.response_models import IssueCategoryResponse
from store.messages import Messages
from store.thread import Thread
from uuid_extensions import uuid7, uuid7str

class CreateIssueProcessor:
    def __init__(self):
        """Initializes the CreateIssueProcessor with necessary helpers and OpenAI client."""
        self.prompt_helper = PromptHelper()
        tp_openai = TpOpenAI()
        self.client = tp_openai.get_openai_client()
        # tp_mongodb = TpMongoDB()
        # self.messages = tp_mongodb.get_mongodb_collection("messages")
        # self.thread = tp_mongodb.get_mongodb_collection("thread")
        self.messages = Messages()
        self.thread = Thread()
        self.create_issue_helper = CreateIssueHelper()

    def request_issue_category(self, issue_description: str) -> IssueCategoryResponse:
        """
        Requests the issue category from the OpenAI model.

        Returns:
            str: The parsed issue category from the model's response.
        """
        logger.info(issue_description)

        messages = [
            {"role": "system", "content": self.create_issue_helper.get_issue_category_prompt()},
            {"role": "system", "content": self.prompt_helper .get_sys_guard()},
            {"role": "user", "content": issue_description}
        ]

        threadId = uuid7str()
        entityId = uuid7str()

        # self.messages.store_messages(messages[0], threadId, entityId, "bot")
        # self.messages.store_messages(messages[1], threadId, entityId, "bot")
        self.messages.store_messages(messages[2], threadId, entityId, "tenant")


        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format = IssueCategoryResponse
        )

        category: IssueCategoryResponse = completion.choices[0].message.parsed

        self.messages.store_messages({"role": "assistant", "content": category.issue_category}, threadId, entityId, "tenant")

        self.thread.store_thread(threadId, category=category.issue_category)

        logger.info(category.issue_category)

        return category

    def request_address(self, address: str) -> str:
        """
        Requests the address from the user.

        Returns:
            str: The parsed address from the model's response.
        """
        messages = [
            {"role": "system", "content": self.create_issue_helper.get_address_prompt()},
            {"role": "system", "content": self.prompt_helper .get_sys_guard()},
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format = str
        )

        return completion.choices[0].message.parsed
    
    def request_address_validator(self, address: str, threadId: str, entityId: str) -> AddressResponse:
        """
        Requests the address from the user.

        Returns:
            str: The parsed address from the model's response.
        """

        messages = [
            {"role": "system", "content": self.create_issue_helper.get_address_validator_prompt()},
            {"role": "system", "content": self.prompt_helper .get_sys_guard()},
            {"role": "user", "content": address},
        ]

        # self.messages.store_messages(messages[0], threadId, entityId, "bot")
        # self.messages.store_messages(messages[1], threadId, entityId, "bot")
        self.messages.store_messages(messages[2], threadId, entityId, "tenant")

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format = AddressResponse
        )

        validated_address: AddressResponse = completion.choices[0].message.parsed

        self.messages.store_messages({"role": "assistant", "content": validated_address.dict()}, threadId, entityId, "tenant")

        return validated_address

    def request_issue_description(self) -> str:
        """
        Requests the issue description from the user.

        Returns:
            str: The parsed issue description from the model's response.
        """
        messages = [
            {"role": "system", "content": self.create_issue_helper.get_issue_description()},
            {"role": "system", "content": self.prompt_helper .get_sys_guard()},
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format = str
        )



        return completion.choices[0].message.parsed

    def request_issue_dates(self, issue_dates: str) -> IssueDates:
        """
        Requests the issue dates from the user.

        Returns:
            str: The parsed issue dates from the model's response.
        """
        messages = [
            {"role": "system", "content": self.create_issue_helper.get_issue_dates()},
            {"role": "system", "content": self.prompt_helper .get_sys_guard()},
            {"role": "user", "content": issue_dates},
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format = IssueDates
        )

        return completion.choices[0].message.parsed
    
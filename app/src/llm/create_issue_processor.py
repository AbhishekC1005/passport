import datetime

from config import tp_config
from model.address_response import AddressResponse
from model.issue_dates import IssueDates
from model.message_analysis_response import AnalysisResponse
from prompt.create_issue_helper import CreateIssueHelper
from prompt.prompt_helper import PromptHelper
from .tp_openai import TpOpenAI
from model.response_models import IssueCategoryResponse
from store.messages import Messages
from store.thread import Thread
from loguru import logger
from tools.date_tool import DateTool


class CreateIssueProcessor:
    def __init__(self):
        """Initializes the CreateIssueProcessor with necessary helpers and OpenAI client."""
        self.prompt_helper = PromptHelper()
        tp_openai = TpOpenAI()
        self.client = tp_openai.get_openai_client()
        self.messages = Messages()
        self.thread = Thread()
        self.create_issue_helper = CreateIssueHelper()
        self.date_tool = DateTool()

    def analyze_message(self, thread_id: str, message: str, context: str) -> AnalysisResponse:

        messages = [
            {"role": "system", "content": self.create_issue_helper.get_analyze_message_prompt()},
            {"role": "user", "content": message},
            {"role": "system", "content": context}
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format=AnalysisResponse
        )

        analysis: AnalysisResponse = completion.choices[0].message.parsed

        logger.info("NEW ANALYSIS GENERATED!")

        logger.info(analysis.model_dump())

        past_analysis_dict = self.thread.get_analysis(thread_id)
        past_analysis = AnalysisResponse(**past_analysis_dict) if past_analysis_dict else None

        if past_analysis is None:
            logger.error("NO HISTORY FOUND!!")
            self.thread.store_analysis(thread_id, analysis)
            return analysis

        if analysis.category == "start_date":
            logger.info("DATE")
            past_analysis.issue.start_date = self.date_tool.map_relative_to_date(analysis.response)
            logger.info(past_analysis.issue.start_date)

        if analysis.category == "description":
            logger.info("DESCRIPTION")
            past_analysis.issue.description = analysis.issue.description + "\n" + past_analysis.issue.description
            past_analysis.issue.severity = analysis.issue.severity

        if analysis.category == "room":
            logger.info("ROOM")
            past_analysis.issue.room = analysis.issue.room

        if analysis.category == "notes":
            logger.info("NOTES")
            past_analysis.issue.access_notes = past_analysis.issue.access_notes + "\n" + analysis.issue.access_notes

        past_analysis.response = analysis.response
        past_analysis.category = analysis.category

        self.thread.store_analysis(thread_id, past_analysis)

        return past_analysis

    def request_issue_category(self, issue_description: str) -> IssueCategoryResponse:
        """
        Requests the issue category from the OpenAI model.

        Returns:
            str: The parsed issue category from the model's response.
        """

        messages = [
            {"role": "system", "content": self.create_issue_helper.get_issue_category_prompt()},
            {"role": "user", "content": issue_description}
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format=IssueCategoryResponse
        )

        category: IssueCategoryResponse = completion.choices[0].message.parsed

        return category

    def request_address(self, address: str) -> str:
        """
        Requests the address from the user.

        Returns:
            str: The parsed address from the model's response.
        """
        messages = [
            {"role": "system", "content": self.create_issue_helper.get_address_prompt()},
            {"role": "system", "content": self.prompt_helper.get_sys_guard()},
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format=str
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
            {"role": "system", "content": self.prompt_helper.get_sys_guard()},
            {"role": "user", "content": address},
        ]

        self.messages.store_messages(messages[2], threadId, entityId, "tenant")

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format=AddressResponse
        )

        validated_address: AddressResponse = completion.choices[0].message.parsed

        self.messages.store_messages({"role": "assistant", "content": validated_address.dict()}, threadId, entityId,
                                     "tenant")

        return validated_address

    def request_issue_description(self) -> str:
        """
        Requests the issue description from the user.

        Returns:
            str: The parsed issue description from the model's response.
        """
        messages = [
            {"role": "system", "content": self.create_issue_helper.get_issue_description()},
            {"role": "system", "content": self.prompt_helper.get_sys_guard()},
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format=str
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
            {"role": "system", "content": self.prompt_helper.get_sys_guard()},
            {"role": "user", "content": issue_dates},
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format=IssueDates
        )

        return completion.choices[0].message.parsed

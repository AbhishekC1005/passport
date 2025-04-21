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


class CreateIssueProcessor:
    def __init__(self):
        """Initializes the CreateIssueProcessor with necessary helpers and OpenAI client."""
        self.prompt_helper = PromptHelper()
        tp_openai = TpOpenAI()
        self.client = tp_openai.get_openai_client()
        self.messages = Messages()
        self.thread = Thread()
        self.create_issue_helper = CreateIssueHelper()

    def analyze_message(self, message: str, context: str) -> str:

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

        return analysis.response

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
            response_format = IssueCategoryResponse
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
    
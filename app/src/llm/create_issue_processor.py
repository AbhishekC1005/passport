from config import tp_config
from model.address_response import AddressResponse
from model.issue_dates import IssueDates
from model.sentiment_extract import SentimentExtract
from prompt.create_issue_helper import CreateIssueHelper
from prompt.prompt_helper import PromptHelper
from prompt.sentiment_helper import SentimentHelper
from .tp_openai import TpOpenAI

class CreateIssueProcessor:
    def __init__(self):
        """Initializes the CreateIssueProcessor with necessary helpers and OpenAI client."""
        self.prompt_helper = PromptHelper()
        tp_openai = TpOpenAI()
        self.client = tp_openai.get_openai_client()
        self.create_issue_helper = CreateIssueHelper()

    def request_issue_category(self) -> str:
        """
        Requests the issue category from the OpenAI model.

        Returns:
            str: The parsed issue category from the model's response.
        """
        messages = [
            {"role": "system", "content": self.create_issue_helper.get_issue_category_prompt()},
            {"role": "system", "content": self.prompt_helper .get_sys_guard()},
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format = str
        )

        return completion.choices[0].message.parsed

    def request_address(self) -> str:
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
    
    def request_address_validator(self, address: str) -> str:
        """
        Requests the address from the user.

        Returns:
            str: The parsed address from the model's response.
        """
        messages = [
            {"role": "system", "content": self.create_issue_helper.get_address_prompt()},
            {"role": "system", "content": self.prompt_helper .get_sys_guard()},
            {"role": "user", "content": address},
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format = AddressResponse
        )

        return completion.choices[0].message.parsed

    def request_issue_description(self) -> bool:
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
    
    def request_issue_dates(self) -> bool:
        """
        Requests the issue dates from the user.

        Returns:
            str: The parsed issue dates from the model's response.
        """
        messages = [
            {"role": "system", "content": self.create_issue_helper.get_issue_dates()},
            {"role": "system", "content": self.prompt_helper .get_sys_guard()},
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format = IssueDates
        )

        return completion.choices[0].message.parsed
    
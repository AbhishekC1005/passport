from config import tp_config
from llm.tp_openai import TpOpenAI
from model.suggestion_request import SuggestionRequest
from model.suggestions_response import SuggestionsResponse
from prompt.prompt_helper import PromptHelper
from prompt.suggestions_helper import SuggestionsHelper


class SuggestionsProcessor:
    def __init__(self):
        """Initializes the CreateIssueProcessor with necessary helpers and OpenAI client."""
        self.prompt_helper = PromptHelper()
        tp_openai = TpOpenAI()
        self.client = tp_openai.get_openai_client()
        self.suggestions_helper = SuggestionsHelper()

    def generate(self, suggestion_request: SuggestionRequest):
        messages = [
            {"role": "system", "content": self.suggestions_helper.get_suggestions_generation_prompt()},
            {"role": "user", "content": suggestion_request.description}
        ]


        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format=SuggestionsResponse
        )

        suggestions: SuggestionsResponse = completion.choices[0].message.parsed

        return suggestions


from pydantic import BaseModel


class SuggestionRequest(BaseModel):
    description: str

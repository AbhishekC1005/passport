from typing import List
from pydantic import BaseModel


class Suggestion(BaseModel):
    title: str
    steps: List[str]
    tools_required: List[str]
    estimated_time: str
    difficulty: str


class SuggestionsResponse(BaseModel):
    suggestions: List[Suggestion]


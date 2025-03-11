from loguru import logger
from fastapi import APIRouter, HTTPException

from llm.suggestions_processor import SuggestionsProcessor
from model.suggestion_request import SuggestionRequest
from model.suggestions_response import SuggestionsResponse

router = APIRouter(prefix="/api/v1/suggestions")
suggestions_processor = SuggestionsProcessor()


@router.post("")
def add_suggestion(suggestion_request: SuggestionRequest) -> SuggestionsResponse:
    try:
        suggestions = suggestions_processor.generate(suggestion_request)
        return suggestions
    except Exception as e:
        logger.error(f"Error processing chat request: {e}")
        raise HTTPException(status_code=500, detail="Error generating suggestions")

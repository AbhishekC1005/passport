from fastapi import APIRouter

from llm.sentiment_processor import SentimentProcessor
from llm.tp_openai import TpOpenAI  # Ensure this import is correct
from model.sentiment_extract import SentimentExtract
from model.sentiment_request import SentimentRequest

router = APIRouter(prefix="/api/v1/sentiment")
sentiment_processor = SentimentProcessor()

@router.post("/classify/", tags=["sentiment"], response_model=SentimentExtract)
async def classify_sentiment(request: SentimentRequest) -> SentimentExtract:
    sentiment_result: SentimentExtract = sentiment_processor.sentiment_processing(request.text)
    return sentiment_result

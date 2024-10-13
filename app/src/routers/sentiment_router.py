from fastapi import APIRouter
from llm.tp_openai import TpOpenAI  # Ensure this import is correct
from model.sentiment_extract import SentimentExtract

router = APIRouter(prefix="/api/v1/sentiment")

@router.post("/classify/", tags=["sentiment"])
async def classify_sentiment(text: str) -> SentimentExtract:
    tp_openai = TpOpenAI()
    sentiment_result = tp_openai.sentiment_processing(text)
    return sentiment_result


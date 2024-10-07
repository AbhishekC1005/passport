from pydantic import BaseModel

class SentimentExtract(BaseModel):
    sentiment: str
    confidence: float
    keywords: list[str]

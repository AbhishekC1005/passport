from loguru import logger
from fastapi import APIRouter, HTTPException
from llm.summary_and_message_processor import SummaryMessageProcessor
from model.summary_response import SummaryResponse
from model.thread import Thread

router = APIRouter(prefix="/api/v1")
summary_processor = SummaryMessageProcessor()

@router.post("/summary/{thread_id}")
async def summarize(thread_id : str) -> SummaryResponse:

    try:
        summary = summary_processor.summarize_thread(thread_id)
        return summary
    except Exception as e:
        logger.error(f"Error summarizing thread: {e}")
        raise HTTPException(status_code=500, detail="Error summarizing thread")

@router.get("/summary/{thread_id}")
async def get_summary(thread_id: str) -> SummaryResponse:

    try:
        summary = summary_processor.fetch_summary(thread_id)
        return summary
    except Exception as e:
        logger.error(f"Summary not found for thread: {thread_id}")
        raise HTTPException(status_code=404, detail="Summary not found")

@router.get("/history/{thread_id}")
async def get_history(thread_id: str) -> dict:

    history = summary_processor.fetch_history(thread_id)
    return history



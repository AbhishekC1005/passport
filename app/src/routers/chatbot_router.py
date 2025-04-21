from loguru import logger
from fastapi import APIRouter, HTTPException
from llm.chat_processor import ChatProcessor
from model.chat_request import ChatRequest

router = APIRouter(prefix="/api/v1/chat")
chat_processor = ChatProcessor()


@router.post("")
def chat(chat_request: ChatRequest):
    try:
        response = chat_processor.chat(chat_request)
        return {"response": response}
    except Exception as e:
        logger.error(f"Error processing chat request: {e}")
        raise HTTPException(status_code=500, detail="Error generating response")




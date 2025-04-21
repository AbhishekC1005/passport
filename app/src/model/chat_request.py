from typing import Optional

from pydantic import BaseModel


class ChatRequest(BaseModel):
    thread_id: Optional[str] = None
    persona: str
    persona_id: str
    user_message: str

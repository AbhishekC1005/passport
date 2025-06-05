from typing import Optional

from pydantic import BaseModel


class ChatRequest(BaseModel):
    entity: str
    entity_id: str
    persona: str
    persona_id: str
    user_message: str

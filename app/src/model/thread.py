from datetime import datetime

from pydantic import BaseModel


class Thread(BaseModel):
    threadId: str
    raised_on: datetime
    issue_category: str

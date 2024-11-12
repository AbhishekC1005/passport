from pydantic import BaseModel
from datetime import date
from typing import Optional

# ... existing code ...

class IssueDates(BaseModel):
    issue_start_date: date
    last_occurrence_date: date
    is_ongoing: bool

from typing import Optional
from pydantic import BaseModel, field_validator
from datetime import datetime

class PassportExtract(BaseModel):
    first_name: str
    middle_name: Optional[str]
    last_name: str
    passport_number: str
    nationality: str
    date_of_birth: str
    gender: str
    expiry_date: str
    is_expired: bool
    orientation: str

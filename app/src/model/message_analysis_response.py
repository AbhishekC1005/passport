import datetime

from pydantic import BaseModel


class Issue(BaseModel):
    room: str
    category: str
    description: str
    severity: str
    start_date: str
    access_notes: str


class AnalysisResponse(BaseModel):
    category: str
    response: str
    issue: Issue



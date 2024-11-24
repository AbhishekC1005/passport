from pydantic import BaseModel

class IssueDescriptionRequest(BaseModel):
    issue_description: str

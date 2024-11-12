from pydantic import BaseModel

class IssueDescriptionResponse(BaseModel):
    issue_description: str

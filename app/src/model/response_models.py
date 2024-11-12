from pydantic import BaseModel

class IssueCategoryResponse(BaseModel):
    issue_category: str

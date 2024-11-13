from pydantic import BaseModel, field_validator
class ImageFault(BaseModel):
    issue_name : str
    issue_type : str
    severity : str
    self_troubleshooting : bool
    troubleshooting : list[str]
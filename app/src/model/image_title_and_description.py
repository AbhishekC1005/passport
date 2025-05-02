from pydantic import BaseModel
class ImageTitleAndDescription(BaseModel):
    title: str
    description: str
from pydantic import BaseModel

class ImageDescription(BaseModel):
    property_type: str
    room: str
    description: str

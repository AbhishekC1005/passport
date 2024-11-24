from pydantic import BaseModel

class InventoryItem(BaseModel):
    name: str
    quantity: int
    description: str

class ImageDescription(BaseModel):
    property_type: str
    room: str
    description: str
    inventory: list[InventoryItem]



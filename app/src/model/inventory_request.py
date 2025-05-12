from pydantic import BaseModel


class InventoryRequest(BaseModel):
    url: str
    def getUrl(self):
        return self.url

from pydantic import BaseModel


class ImageRequest(BaseModel):
    url: str
    category: str

    def getUrl(self):
        return self.url

    def getCategory(self):
        return self.category
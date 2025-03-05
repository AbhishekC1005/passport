from pydantic import BaseModel


class PassportRequest(BaseModel):
    url: str

    def getUrl(self):
        return self.url

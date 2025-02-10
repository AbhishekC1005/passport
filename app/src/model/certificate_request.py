from pydantic import BaseModel


class CertificateRequest(BaseModel):
    url: str

    def getUrl(self):
        return self.url
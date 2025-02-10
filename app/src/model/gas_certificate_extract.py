from pydantic import BaseModel
from model.appliance_extract import ApplianceExtract


class GasCertificateExtract(BaseModel):
    appliances: list[ApplianceExtract]
    next_inspection_due: str

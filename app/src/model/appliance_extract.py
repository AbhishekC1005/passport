from pydantic import BaseModel


class ApplianceExtract(BaseModel):
    location: str
    appliance_type: str
    make: str
    model: str
    flue_type: str
    landlords_appliance: str
    appliance_inspected: str


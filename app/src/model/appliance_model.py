from model.appliance_extract import ApplianceExtract
from pydantic import BaseModel


class Appliance(BaseModel):
    gas_cert_id: str
    location: str
    appliance_type: str
    make: str
    model: str
    flue_type: str
    landlords_appliance: str
    appliance_inspected: str

    def fetch_from_appliance_extract(self, extract: ApplianceExtract, gas_cert_id: str):
        self.gas_cert_id = gas_cert_id
        self.location = extract.location
        self.appliance_type = extract.appliance_type
        self.make = extract.make
        self.model = extract.model
        self.flue_type = extract.flue_type
        self.landlords_appliance = extract.landlords_appliance
        self.appliance_inspected = extract.appliance_inspected

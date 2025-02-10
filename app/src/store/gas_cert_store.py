from database.tp_mongodb import TpMongoDB
from model.gas_certificate_model import GasCertificate
from model.gas_certificate_extract import GasCertificateExtract
from model.appliance_model import Appliance
from model.appliance_extract import ApplianceExtract
from uuid_extensions import uuid7str

class GasCertStore:
    def __init__(self):
        tp_mongodb = TpMongoDB()
        self.gas_cert_collection = tp_mongodb.get_mongodb_collection("gas_certificates")
        self.appliance_collection = tp_mongodb.get_mongodb_collection("appliances")

    def insert_gas_certificate(self, extract: GasCertificateExtract):
        # gas_cert_id = uuid7str()
        gas_cert = GasCertificate(extract.next_inspection_due)
        self.gas_cert_collection.insert_one(gas_cert.__dict__)
        appliances: list[ApplianceExtract] = extract.appliances
        for appliance in appliances:
            app = Appliance()
            app.fetch_from_appliance_extract(appliance)
            self.appliance_collection.insert_one(app.__dict__)



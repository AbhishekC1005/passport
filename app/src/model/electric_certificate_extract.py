from pydantic import BaseModel


class ElectricCertificateExtract(BaseModel):
    reason_for_producing_report: str
    date_of_inspection: str
    date_of_last_inspection: str
    extent_of_installation_covered: str
    general_condition_of_installation: str
    recommended_date_for_next_inspection: str
    reason_for_further_inspection: str

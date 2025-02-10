from pydantic import BaseModel


class GasCertificate:
    next_inspection_due: str

    def __init__(self, next_inspection_due):
        self.next_inspection_due = next_inspection_due

    def set_next_inspection_due(self, next_inspection_due):
        self.next_inspection_due = next_inspection_due

from pydantic import BaseModel


class AddressResponse(BaseModel):
    house_name_or_number: str
    street: str
    postcode: str
    town_or_city: str
    country: str
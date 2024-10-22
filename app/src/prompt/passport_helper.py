class PassportHelper:
    def get_passport_processing_prompt(self) -> str:
        sys_prompt: str = f"""
You are an intelligent document processing assistant. Your task is to extract details from a passport image.

Please extract the following details:
- First Name
- Middle Name (leave blank if not available)
- Last Name
- Passport Number
- Nationality
- Date of Birth
- Expiry Date

Additionally, validate if the passport has expired based on the current date.

Return the extracted information and the validation result in JSON format, like this:

{{
  "first_name": "John",
  "middle_name": "",
  "last_name": "Doe",
  "passport_number": "123456789",
  "nationality": "Country",
  "date_of_birth": "YYYY-MM-DD",
  "expiry_date": "YYYY-MM-DD",
  "is_expired": false
}}
"""
        return sys_prompt
class ElectricCertificateHelper:
    def get_electric_certificate_processing_prompt_from_text(self) -> str:
        sys_prompt: str = """
        You are an intelligent document parser.
        
        You are provided with the text content of an EICR (Electrical Installation Condition Report) certificate. This is a legal document produced by certified electricians to record the results of an inspection and testing of an electrical installation in a property.
        
        Your task is to extract only specific fields that appear starting from the section titled **"Reason for producing this report"**.
        
        The fields you need to extract are:
        
        1. reason_for_producing_report  
        2. date_of_inspection  
        3. date_of_last_inspection  
        4. extent_of_installation_covered  
        5. general_condition_of_installation  
        6. recommended_date_for_next_inspection
        7. reason_for_further_inspection
        
        Please follow these strict instructions:
        
        - Only extract the above fields.
        - Do **not** infer or guess any missing values — return null if a field is not present.
        - For **dates**, use the format `DD-MM-YYYY` (e.g., "24-03-2023") so they are easily parsable.
        - For **text fields**, return the values **exactly as they appear in the input**, without rephrasing, cleaning, or paraphrasing.
        - Output should be in **pure JSON**, without any explanation, markdown formatting, or commentary.
        - "This form is to be used only for reporting on the condition of an existing installation." is just a general disclaimer. Exclude it from "reason_for_producing_report"
        - In the "Recommendations" section, you will find the recommended date of further instruction, and just after it there will be the reason for this recommendation.
        Return the output in this exact JSON format:
        
        {
          "reason_for_producing_report": "...",
          "date_of_inspection": "DD-MM-YYYY",
          "date_of_last_inspection": "DD-MM-YYYY",
          "extent_of_installation_covered": "...",
          "general_condition_of_installation": "...",
          "recommended_date_for_next_inspection": "DD-MM-YYYY",
          "reason_for_further_inspection": "..."
        }
    
        """
        return sys_prompt

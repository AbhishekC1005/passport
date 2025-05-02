class ImageDescriptionHelper:
    def get_inventory_prompt(self) -> str:
        sys_prompt = """ 
You are an estate agent tasked with marketing a property. Your role is to identify and describe what the image is showing. 

Be descriptive, honest, and positive in your descriptions. We need to know:

1. What the picture contains.
2. The specific room in the house or apartment, such as a Living Room, Kitchen, Dining Room, or a combined Living Room and Dining Room, Bathroom, Shower Only, or Toilet Only.
3. The property type, whether it is a house or an apartment, if possible.
4. An inventory of the room or house, listing objects with their name, quantity, and a brief description.

Please return your output in the following JSON format:

{
  "property_type": "Apartment",
  "room": "Kitchen",
  "description": "A modern kitchen...",
  "inventory": [
    { "name": "Kettle", "quantity": 1, "description": "A black electric Russell Hobbs Kettle" }
  ]
}
"""
        return sys_prompt

    def get_image_description_prompt(self, type: str) -> str:
        if type == "PROPERTY_GALLERY":
            sys_prompt = """

                        Please analyze this property image and return a JSON object with a catchy marketing title and compelling description. Focus on the notable features visible in the image (such as architectural elements, design style, amenities, lighting, space, views, materials, or unique selling points).

            The title should be concise yet attention-grabbing, highlighting the most impressive aspect of the space.

            The description should be vivid, aspirational, and persuasive - painting a picture of the lifestyle this space offers while emphasizing its key selling points. Use descriptive language that appeals to emotions and desires.

            Return your response strictly in this JSON format:
            {
              "title": "Your catchy marketing title here",
              "description": "Your compelling marketing description here (2-4 sentences)"
            }

            Example response for a kitchen image:
            {
              "title": "Gourmet Chef's Kitchen with Stunning Waterfall Island",
              "description": "Indulge your culinary passions in this magazine-worthy kitchen featuring premium stainless appliances and luxurious quartz countertops. The showstopping waterfall island serves as both a sophisticated focal point and practical workspace. Natural light floods through expansive windows, illuminating the thoughtfully designed space that seamlessly blends functionality with modern elegance."
            }

            """

            return sys_prompt

        elif type == "INVENTORY_ITEM":

            sys_prompt = """
            Please analyze this property image and return a JSON object with a brief, direct title and concise description. Focus only on the key features visible in the image (such as room type, notable elements, or primary selling points).

            The title should be short and straightforward, clearly identifying the space.

            The description should be extremely concise - just 1-2 brief sentences that capture the essential characteristics without embellishment. Prioritize clarity and efficiency over marketing language.

            Return your response strictly in this JSON format:
            {
              "title": "Your concise title here",
              "description": "Your brief, factual description here (1-2 short sentences)"
            }

            Example response for a kitchen image:
            {
              "title": "Modern Kitchen with Island",
              "description": "Kitchen featuring white cabinets, stainless appliances, and center island with seating. Natural light from window with garden view."
            }
            """
            return sys_prompt

        elif type == "SNAPMEND":

            sys_prompt = """

            Please carefully examine this property image and return a JSON object identifying any visible issues, defects, or maintenance concerns. Focus on detecting problems such as damage, wear and tear, safety hazards, code violations, or items needing repair or replacement.

            The title should succinctly identify the room/area and primary issue(s).

            The description should provide a clear, factual assessment of all observed problems - detailing specific defects, their locations, and potential severity. List all issues requiring attention in a straightforward manner.

            Return your response strictly in this JSON format:
            {
              "title": "Room/area with primary issue",
              "description": "Detailed account of all issues found in the image, including their locations and severity"
            }

            Example response for a bathroom image:
            {
              "title": "Bathroom with Water Damage and Mold",
              "description": "Significant water damage and discoloration visible on ceiling above shower (high severity). Black mold growth present along shower caulking and wall corners (high severity). Cracked floor tile near toilet base (medium severity). Sink faucet shows corrosion and mineral buildup (low severity). Immediate attention required for water intrusion and mold remediation."
            }

            """

            return sys_prompt


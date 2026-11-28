def build_prompt(text: str) -> str:
    return f"""
You MUST return ONLY valid JSON.
Do NOT include any text before or after JSON.

STRICT RULES:
- No explanation
- No extra text
- No markdown
- Only JSON

FORMAT:

{{
  "company_name": "string",
  "summary": "string",
  "next_steps": "string",
  "next_contact_date": "string",
  "contact_person": "string"
}}

TEXT:
{text}
"""
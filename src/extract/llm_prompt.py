def build_prompt(text: str) -> str:
    return f"""
You are a private enterprise M&A extraction engine.

Your task:
Return ONLY a valid JSON object.
Do NOT include explanations, markdown, bullet points, or extra text.

The JSON MUST have EXACTLY these keys:
- summary
- next_steps
- owner
- last_contact_date
- next_contact_date

Rules:
- Dates format: DD.MM.YYYY
- If unknown, use empty string ""
- Summary must be 2–3 executive sentences
- Output must start with {{ and end with }}

Text:
\"\"\"
{text}
\"\"\"
"""

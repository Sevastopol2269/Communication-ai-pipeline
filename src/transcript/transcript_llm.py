from src.extract.local_llm import run_llm
import json
import re


# ✅ Build strong prompt
def build_transcript_prompt(text):
    return f"""
You are an expert M&A analyst.

Analyze the following meeting transcript and extract structured insights.

Transcript:
{text}

Return ONLY valid JSON in ONE LINE (no explanation, no markdown, no code blocks).

FORMAT:
{{
    "target_company": "ONLY the company being acquired or merged",
    "summary": "brief summary",
    "decisions": ["decision1", "decision2"],
    "actions": ["Person → task with deadline if available"]
}}

RULES:
- Output MUST be valid JSON
- Output MUST be in ONE LINE
- Do NOT include any text before or after JSON
- Do NOT use markdown (no ```json)
- "decisions" MUST be a list of strings
- "actions" MUST be a list of strings
- Each action must include responsible person if available
- Identify ONLY the TARGET company (not the acquiring company)
- If data is missing, return empty string "" or empty list []
"""


# ✅ Run LLM and parse output
def run_transcript_llm(text):
    output = run_llm(build_transcript_prompt(text))

    import json, re

    print("\n===== TRANSCRIPT LLM OUTPUT =====")
    print(output)

    # -----------------------------------
    # ✅ STEP 1: Extract JSON block safely
    # -----------------------------------
    json_text = None

    # Case 1: ```json block
    code_block = re.search(r"```json\s*(\{[\s\S]*?\})\s*```", output)
    if code_block:
        json_text = code_block.group(1)

    # Case 2: plain JSON
    if not json_text:
        matches = re.findall(r"\{[\s\S]*\}", output)
        if matches:
            json_text = matches[-1]

    # If nothing found → fail safely
    if not json_text:
        print("❌ No JSON detected")
        return {
            "target_company": "",
            "summary": "",
            "decisions": "",
            "actions": ""
        }

    # -----------------------------------
    # ✅ STEP 2: CLEAN JSON (IMPORTANT)
    # -----------------------------------
    json_text = json_text.replace("\n", " ")

    # Remove trailing commas
    json_text = re.sub(r",\s*}", "}", json_text)
    json_text = re.sub(r",\s*]", "]", json_text)

    # Fix smart quotes / apostrophes
    json_text = json_text.replace("'", '"')

    # -----------------------------------
    # ✅ STEP 3: TRY PARSING
    # -----------------------------------
    try:
        data = json.loads(json_text)

    except Exception as e:
        print("⚠️ First parse failed, trying fallback...")

        # -----------------------------------
        # 🔁 FALLBACK: extract fields manually
        # -----------------------------------
        def extract_field(name):
            match = re.search(rf'"{name}"\s*:\s*"(.*?)"', json_text)
            return match.group(1) if match else ""

        return {
            "target_company": extract_field("target_company"),
            "summary": extract_field("summary"),
            "decisions": extract_field("decisions"),
            "actions": extract_field("actions")
        }

    # -----------------------------------
    # ✅ STEP 4: NORMALIZE OUTPUT
    # -----------------------------------
    def clean_field(value):

        # List → string
        if isinstance(value, list):
            return ", ".join([str(v) for v in value])

        # Dict → string
        if isinstance(value, dict):
            result = []
            for k, v in value.items():
                if isinstance(v, list):
                    for item in v:
                        result.append(f"{k}: {item}")
                else:
                    result.append(f"{k}: {v}")
            return ", ".join(result)

        # String → clean
        if isinstance(value, str):
            return value.strip()

        return ""

    return {
        "target_company": clean_field(data.get("target_company", "")),
        "summary": clean_field(data.get("summary", "")),
        "decisions": clean_field(data.get("decisions", "")),
        "actions": clean_field(data.get("actions", ""))
    }
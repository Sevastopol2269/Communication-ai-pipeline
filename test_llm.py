from src.extract.local_llm import run_llm

prompt = """
You MUST respond with ONLY valid JSON.
Do NOT include explanations, text, or markdown.

Return EXACTLY this JSON and nothing else:
{"status":"ok"}
"""

print(run_llm(prompt))

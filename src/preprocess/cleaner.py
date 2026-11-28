import re

def clean_text(text: str) -> str:
    # Remove extra spaces
    text = text.strip()

    # Normalize newlines
    text = text.replace("\r", "")

    # Remove excessive blank lines
    text = re.sub(r"\n+", "\n", text)

    return text
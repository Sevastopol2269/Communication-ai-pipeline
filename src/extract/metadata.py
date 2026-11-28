from datetime import datetime

def get_extraction_date() -> str:
    """
    Date when the information is added to the pipeline.
    Must NOT change for existing rows.
    """
    return datetime.now().strftime("%d.%m.%Y")


def get_source_document_type(file_path: str) -> str:
    """
    Infer document type from file extension.
    """
    file_path = file_path.lower()

    if file_path.endswith(".txt"):
        return "Email"
    elif file_path.endswith(".pdf"):
        return "PDF"
    elif file_path.endswith(".docx"):
        return "Word"
    else:
        return "Unknown"

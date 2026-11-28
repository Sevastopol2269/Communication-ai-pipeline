from docx import Document
import os

def convert_docx_to_txt(docx_path):
    doc = Document(docx_path)

    text = "\n".join([para.text for para in doc.paragraphs])

    txt_path = docx_path.replace(".docx", ".txt")

    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(text)

    return txt_path
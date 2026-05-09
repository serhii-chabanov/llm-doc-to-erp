import json
import re
from pathlib import Path
import PyPDF2

FILES_FOLDER_PATH = Path(__file__).resolve().parent.parent / "files"
CARRIERS_MAP = {
    "...": "...",
    "...": "...",
    "...": "..."
}

def extract_text_from_pdf(file_path: Path) -> str:
    with open(file_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        raw_text = '\n'.join([page.extract_text() or '' for page in reader.pages])
        return clean_newlines(raw_text)

def clean_newlines(text: str) -> str:
    return re.sub(r'(?<![\.\:\n])\n(?![\n])', ' ', text)

def detect_carrier(text: str) -> str | None:
    for ua_name, en_name in CARRIERS_MAP.items():
        if ua_name.upper() in text.upper():
            return en_name
    return None

def detect_operation(text: str) -> str | None:
    if "перевезення" in text.lower():
        return "..."
    elif "митн" in text.lower():
        return "..."
    return None

def process_pdf_to_json(file_name: str, output_json_name: str = "pdf_to_text.json") -> dict:
    file_path = FILES_FOLDER_PATH / file_name
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    pdf_text = extract_text_from_pdf(file_path)

    carrier = detect_carrier(pdf_text)
    operation = detect_operation(pdf_text)

    result = {
        "carrier": carrier,
        "operation": operation,
        "text": pdf_text.strip()
    }

    output_path = FILES_FOLDER_PATH / output_json_name
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    return result

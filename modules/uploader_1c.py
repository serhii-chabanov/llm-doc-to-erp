import requests
import json
from pathlib import Path

def send_ai_output(logs: list[str]) -> str:
    logs.append("📤 Відправляємо JSON у 1С")

    CURRENT_FOLDER = Path(__file__).resolve().parent
    FILES_FOLDER_PATH = CURRENT_FOLDER.parent / "files"
    output_path = FILES_FOLDER_PATH / "ai_output.json"

    with open(output_path, "r", encoding="utf-8") as file:
        payload = json.load(file)

    url = "..."
    headers = {
        'Content-Type': 'application/json',
        'Authorization': '...'
    }

    response = requests.post(url, headers=headers, json=payload)
    
    logs.append("✅ Відповідь від 1С отримана")
    return response.text

if __name__ == "__main__":
    send_ai_output()


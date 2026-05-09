from modules.sharepoint_crawler import download_files_from_sharepoint, move_file_to_processed_folder
from modules.pdf_to_text import process_pdf_to_json
from modules.ai_processor import ask_gpt
from modules.json_postprocessor import enrich_and_validate
from modules.log_writer import write_log
from modules.uploader_1c import send_ai_output
from modules.email_sender import send_success_email, send_error_email

import json
from pathlib import Path

CURRENT_FOLDER = Path(__file__).resolve().parent
FILES_FOLDER_PATH = CURRENT_FOLDER / "files"
INSTRUCTION_FILE_PATH = CURRENT_FOLDER / "instructions.json"

def load_instructions() -> dict:
    if not INSTRUCTION_FILE_PATH.exists():
        raise FileNotFoundError("❌ Не знайдено файл instructions.json")
    with open(INSTRUCTION_FILE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def main():
    files = download_files_from_sharepoint()

    if not files:
        return

    instructions = load_instructions()

    created_documents = []

    for i, file_info in enumerate(files, start=1):
        logs = [f"📄 Обробка файлу: {file_info['name']}"]
        try:
            pdf_data = process_pdf_to_json(file_info['name'])
            text = pdf_data["text"]
            carrier = pdf_data.get("carrier")
            operation = pdf_data.get("operation")

            if not carrier or not operation:
                raise ValueError("Не визначено carrier або operation")

            key = f"{carrier.upper()}_{operation.upper()}"
            universal = instructions.get("UNIVERSAL", "")
            specific = instructions.get(key, "")

            if not specific:
                raise KeyError(f"❌ Не знайдено інструкцію для ключа {key}")

            instruction = f"{universal}\n\n{specific}"

            logs.append("🤖 Надсилаємо запит до GPT...")

            ai_response_text = ask_gpt(text, instruction, logs)

            if not ai_response_text:
                raise ValueError(f"GPT не повернув відповідь для файлу {file_info['name']}! Перевір текст або інструкцію.")
            
            ai_response_json = json.loads(ai_response_text)
            ai_response_json = enrich_and_validate(ai_response_json, logs)

            logs.append(
                f"✅ Суми ПДВ перевірено: {ai_response_json['CALC']['price_without_vat']} + "
                f"{ai_response_json['CALC']['all_vat']} = {ai_response_json['CALC']['price_with_vat']}"
            )

            output_path = FILES_FOLDER_PATH / "ai_output.json"
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(ai_response_json, f, ensure_ascii=False, indent=2)

            logs.append(f"✅ Відповідь від GPT збережено у {output_path.name}")

            response_text = send_ai_output(logs)

            logs.append(f"📦 Статус-код відповіді: {getattr(response_text, 'status_code', 'невідомо')}")

            logs.append(f"📩 Сира відповідь від 1С: {response_text[:1000]}")  

            try:
                response_data = json.loads(response_text)
            except json.JSONDecodeError as e:
                logs.append(f"❌ Неможливо розпарсити JSON-відповідь від 1С: {e}")
                logs.append(f"❗ Можливо, 1С повернула HTML або порожню відповідь.")
                raise ValueError(f"Некоректна JSON-відповідь від 1С: {e}\n{response_text[:1000]}")

            if response_data.get("Result") is True:
                logs.append("✅ Файл успішно створено в 1С")

                document_number = response_data.get("DocumentNumber", "Невідомий номер")
                created_documents.append({
                    "file_name": file_info['name'],
                    "document_number": document_number
                })
            else:
                error_msg = response_data.get("Error", "Помилка не вказана")
                logs.append(f"❌ Помилка при створенні файлу в 1С: {error_msg}")
                send_error_email(file_info['name'], error_msg)
            
            move_file_to_processed_folder(file_info['id'])

            local_pdf_path = FILES_FOLDER_PATH / file_info['name']
            if local_pdf_path.exists():
                local_pdf_path.unlink()
                logs.append(f"🗑️ Локальний файл {file_info['name']} видалено.")

            write_log(i, file_info['name'], ai_response_json, logs)
            
        except Exception as e:
            error_log = f"❌ Помилка при обробці {file_info['name']}: {e}"
            logs.append(error_log)
            write_log(i, file_info['name'], {"error": str(e)}, logs)

            send_error_email(file_info['name'], str(e))

    if created_documents:
        send_success_email(created_documents)

if __name__ == "__main__":
    main()

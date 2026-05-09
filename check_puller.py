import os
from pathlib import Path
import subprocess
from modules.sharepoint_crawler import download_files_from_sharepoint, move_file_to_processed_folder
from datetime import datetime

CURRENT_FOLDER = Path(__file__).resolve().parent
FILES_FOLDER_PATH = CURRENT_FOLDER / "files"

def has_new_files():
    try:
        files = download_files_from_sharepoint()
        return files
    except Exception as e:
        print(f"Помилка при перевірці файлів: {e}")
        return []

def run_main_script():
    print("Запускаємо main.py...")
    subprocess.run(["python", "main.py"])

def delete_remaining_files(files):
    for file_info in files:
        try:
            print(f"Переміщаємо файл {file_info['name']} у 'Оброблені' на SharePoint...")
            move_file_to_processed_folder(file_info['id'])
        except Exception as e:
            print(f"Не вдалося перемістити файл {file_info['name']}: {e}")

    pdf_files = FILES_FOLDER_PATH.glob("*.pdf")
    for pdf_file in pdf_files:
        try:
            pdf_file.unlink()
            print(f"Локальний PDF файл {pdf_file.name} видалено.")
        except Exception as e:
            print(f"Не вдалося видалити файл {pdf_file.name}: {e}")

def main_once():
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\nЗапуск перевірки: {now}")
    print("Перевірка SharePoint на нові файли...")
    files = has_new_files()

    if files:
        run_main_script()
        
        files_after_first = has_new_files()
        if files_after_first:
            print("Після першого запуску ще залишилися файли. Запускаємо повторно...")
            run_main_script()

            files_after_second = has_new_files()
            if files_after_second:
                print("Після двох запусків файли все ще залишилися. Видаляємо...")
                delete_remaining_files(files_after_second)
    else:
        print("Нових файлів не знайдено. Завершуємо.\n")

if __name__ == "__main__":

    main_once()


from pathlib import Path
from datetime import datetime

LOG_FILE_PATH = Path(__file__).parent.parent / "files" / "result_logs.txt"

def write_log(index: int, file_name: str, json_result: dict, extra_logs: list[str]) -> None:

    LOG_FILE_PATH.parent.mkdir(exist_ok=True)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    with open(LOG_FILE_PATH, "a", encoding="utf-8") as f:
        f.write(f"\n=== Запис #{index} | Файл: {file_name} | Дата: {now_str} ===\n")
        for line in extra_logs:
            f.write(line + "\n")
        f.write("\n--- Результат JSON ---\n")
        import json
        f.write(json.dumps(json_result, ensure_ascii=False, indent=2))
        f.write("\n\n")

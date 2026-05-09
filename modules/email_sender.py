import smtplib
import json
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

SMTP_HOST = '...' 
SMTP_PORT = '...'
SMTP_USER = '...'
SMTP_PASS = '...'

FROM_EMAIL = '...'
CC_EMAIL = ''

OPERATION_RECIPIENTS = {
    'BROKER': '...',
    'TRANSPORT': '...',
}

PDF_TO_TEXT_JSON = Path(__file__).resolve().parent.parent / "files" / "pdf_to_text.json"

def get_operation_from_json(json_path: Path) -> str:
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data.get("operation", "").upper()
    except Exception as e:
        print(f"⚠️ Не вдалося зчитати operation з JSON: {e}")
        return ""


def send_success_email(documents: list[dict]) -> None:
    operation = get_operation_from_json(PDF_TO_TEXT_JSON)
    to_email = OPERATION_RECIPIENTS.get(operation)

    if not to_email:
        to_email = None

    subject = f"✅ Успішне створення документів в 1С ({len(documents)})"

    doc_list_html = "".join(
        f"<li><b>{doc['file_name']}</b> — номер документа: <b>{doc['document_number']}</b></li>"
        for doc in documents
    )

    html_content = f'''
    <div style="background-color: white; color: black; font-family: Arial, sans-serif; padding: 20px;">
        <p>Шановний(а) колего,</p>
        <p>AI Агент успішно створив наступні документи в 1С:</p>
        <ul>
            {doc_list_html}
        </ul>
        <p>Ви можете перевірити їх у системі.</p>
        <p>Дякуємо!<br>З повагою,<br><b>AI Агент ЦУМа</b></p>
    </div>
    '''

    _send_email(subject, html_content, to_email)


def send_error_email(file_name: str, error_message: str) -> None:
    to_email = CC_EMAIL

    subject = f"❌ Помилка обробки файлу: {file_name}"

    html_content = f'''
    <div style="background-color: white; color: black; font-family: Arial, sans-serif; padding: 20px;">
        <p>Під час обробки файлу <b>{file_name}</b> виникла помилка:</p>
        <pre style="background-color: #f5f5f5; padding: 10px;">{error_message}</pre>
        <p>Будь ласка, перевірте файли або код</p>
        <p>З повагою,<br><b>AI Агент ЦУМ</b></p>
    </div>
    '''

    _send_email(subject, html_content, to_email)


def _send_email(subject: str, html_content: str, to_email: str | None) -> None:
    message = MIMEMultipart('alternative')
    message['Subject'] = subject
    message['From'] = FROM_EMAIL

    if to_email:
        message['To'] = to_email
        if to_email != CC_EMAIL:
            message['Cc'] = CC_EMAIL
            recipients = [to_email, CC_EMAIL]
        else:
            recipients = [CC_EMAIL]
    else:
        message['To'] = CC_EMAIL
        recipients = [CC_EMAIL]

    mime_text = MIMEText(html_content, 'html')
    message.attach(mime_text)

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.sendmail(FROM_EMAIL, recipients, message.as_string())
            print(f"✅ Лист успішно надіслано на {', '.join(recipients)}")
    except Exception as e:
        print(f'❌ Помилка при надсиланні листа: {e}')

import os
import requests
from dotenv import load_dotenv

load_dotenv()

def get_access_token():
    from msal import ConfidentialClientApplication

    tenant_id = os.getenv("TENANT_ID")
    client_id = os.getenv("CLIENT_ID")
    client_secret = os.getenv("CLIENT_SECRET")

    authority = f"https://login.microsoftonline.com/{tenant_id}"
    scopes = ["https://graph.microsoft.com/.default"]

    app = ConfidentialClientApplication(
        client_id=client_id,
        authority=authority,
        client_credential=client_secret
    )

    token_response = app.acquire_token_for_client(scopes=scopes)
    if "access_token" not in token_response:
        raise Exception(f"Token error: {token_response.get('error_description')}")

    return token_response["access_token"]

def get_headers():
    token = get_access_token()
    return {"Authorization": f"Bearer {token}"}


def download_files_from_sharepoint(local_dir="files"):
    headers = get_headers()
    url = "..."
    response = requests.get(url, headers=headers)
    response.raise_for_status()

    data = response.json()
    os.makedirs(local_dir, exist_ok=True)
    downloaded_files = []

    for item in data.get("value", []):
        if item.get("folder") and item.get("name") == "Оброблені":
            continue

        if item.get("file"):
            item_id = item["id"]
            name = item["name"]
            download_url = f"..."
            file_response = requests.get(download_url, headers=headers)
            file_response.raise_for_status()
            local_path = os.path.join(local_dir, name)
            with open(local_path, "wb") as f:
                f.write(file_response.content)
            downloaded_files.append({"name": name, "id": item_id})

    return downloaded_files


def move_file_to_processed_folder(item_id: str, logs: list[str] = None):
    headers = get_headers()
    
    url_folders = ""
    response = requests.get(url_folders, headers=headers)
    response.raise_for_status()
    data = response.json()

    processed_folder_id = next(
        (item.get("id") for item in data.get("value", [])
         if item.get("folder") and item.get("name") == "Оброблені"), None)

    move_url = f"...{item_id}"
    move_body = {"parentReference": {"id": processed_folder_id}}
    move_response = requests.patch(move_url, headers=headers, json=move_body)
    move_response.raise_for_status()

    if logs is not None:
        logs.append(f"✅ Файл {item_id} успішно переміщено до папки 'Оброблені'")

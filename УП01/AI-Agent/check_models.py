"""Проверка списка моделей, доступных текущим учётным данным GigaChat."""
import os
from dotenv import load_dotenv
from gigachat import GigaChat

load_dotenv()
credentials = os.getenv("GIGACHAT_CREDENTIALS")
scope = os.getenv("GIGACHAT_SCOPE")
if not credentials:
    raise SystemExit("Не задана переменная GIGACHAT_CREDENTIALS в локальном .env")

with GigaChat(credentials=credentials, scope=scope,
              ca_bundle_file="certs/russian_trusted_root_ca_pem.crt", timeout=60) as client:
    for model in client.get_models().data:
        print(getattr(model, "id", model))
import logging
import os
from dotenv import load_dotenv
from gigachat import GigaChat
from gigachat.models import ChatMessage
from prompts import SYSTEM_PROMPT
from store import build
from tools import run_agent

load_dotenv()
key = os.getenv("GIGACHAT_CREDENTIALS")
scope = os.getenv("GIGACHAT_SCOPE")

logging.basicConfig(filename="agent.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")

print("Помощник по уборке и домашним делам.")
print("База знаний обновляется из файлов папки knowledge...")
try:
    count = build()
    print(f"База знаний готова. Фрагментов: {count}")
except Exception as error:
    logging.exception("Не удалось подготовить базу знаний")
    raise SystemExit("Ошибка подготовки базы знаний. Проверьте папку knowledge и права на запись.") from error

print("Команды: «очистить», «история», «выход».")
messages = [ChatMessage(role="system", content=SYSTEM_PROMPT)]
max_pairs = 2
exchange_count = 0

def write_log(role, content):
    with open("chat_history.txt", "a", encoding="utf-8") as file:
        file.write(f"{role}: {content}\\n")

with open("chat_history.txt", "a", encoding="utf-8") as file:
    file.write("Новый запуск\\n")

with GigaChat(credentials=key, scope=scope, model="GigaChat-2",
              ca_bundle_file="certs/russian_trusted_root_ca_pem.crt", timeout=60) as client:
    while True:
        user_text = input("> ").strip()
        command = user_text.lower()
        if command == "выход":
            print("Диалог завершён.")
            print("Успешных обменов за запуск:", exchange_count)
            break
        if command == "очистить":
            messages = [messages[0]]
            with open("chat_history.txt", "a", encoding="utf-8") as file:
                file.write("История текущего диалога очищена\\n")
            print("История очищена. Начинаем новый разговор.")
            continue
        if command == "история":
            print("Сообщений в истории:", len(messages))
            for message in messages: print("-", message.role)
            continue
        if not user_text:
            print("Введите текст сообщения.")
            continue
        try:
            tool, answer, sources = run_agent(client, user_text, messages[1:])
            print("Инструмент:", tool)
            print("Помощник:", answer)
            if sources: print("Источники:", ", ".join(sources))
            messages.append(ChatMessage(role="user", content=user_text))
            messages.append(ChatMessage(role="assistant", content=answer))
            write_log("user", user_text)
            write_log("assistant", answer)
            logging.info("Успешный вызов инструмента: %s", tool)
            exchange_count += 1
            if len(messages) > 1 + 2 * max_pairs:
                messages = [messages[0]] + messages[-2 * max_pairs:]
            print("Сообщений в истории:", len(messages))
        except Exception as error:
            logging.error("Сбой обработки запроса: %s", type(error).__name__)
            print("Не удалось обработать запрос. Проверьте базу знаний, настройки API и подключение.")
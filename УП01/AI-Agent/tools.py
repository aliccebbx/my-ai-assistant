"""Разрешённые инструменты агента: поиск по базе знаний и расчёт времени."""
import json
import re
from rag import ask, rag_answer

def cleaning_time(tasks):
    if not isinstance(tasks, list) or not 1 <= len(tasks) <= 20:
        raise ValueError("Нужен список от 1 до 20 задач")
    total, details = 0, []
    for task in tasks:
        if not isinstance(task, dict): raise ValueError("Некорректный формат задачи")
        name, minutes = task.get("name"), task.get("minutes")
        if not isinstance(name, str) or not name.strip(): raise ValueError("Укажите название каждой задачи")
        if type(minutes) is not int or not 1 <= minutes <= 600: raise ValueError("Время должно быть целым числом от 1 до 600 минут")
        total += minutes
        details.append(f"{name.strip()}: {minutes} мин")
    return "Оценка времени: " + "; ".join(details) + f". Всего: {total} мин."

def run_agent(client, question, history=None):
    router = (
        "Выбери инструмент и верни только JSON. Для вопросов о правилах, советах и порядке уборки используй {\\"tool\\":\\"search\\"}. "
        "Для расчёта времени только если пользователь явно указал названия задач и минуты, используй "
        "{\\"tool\\":\\"cleaning_time\\",\\"tasks\\":[{\\"name\\":\\"Кухня\\",\\"minutes\\":20}]}. "
        "Не придумывай названия и числа. Если данных недостаточно, выбери search."
    )
    context = question
    if history:
        lines = []
        for item in history[-4:]:
            role, content = getattr(item, "role", "user"), getattr(item, "content", "")
            if isinstance(content, str) and content.strip(): lines.append(f"{role}: {content}")
        if lines: context = "\n".join(lines) + "\nТекущий вопрос: " + question
    raw = ask(client, router, context).strip()
    raw = re.sub(r"^\\s*```(?:json)?\\s*|\\s*```\\s*$", "", raw, flags=re.I)
    call = json.loads(raw)
    if not isinstance(call, dict): raise ValueError("Ожидался JSON-объект")
    if call.get("tool") == "search":
        answer, sources = rag_answer(client, question, history)
        return "search", answer, sources
    if call.get("tool") == "cleaning_time":
        tasks = call.get("tasks")
        user_texts = [question]
        if history:
            for item in history:
                role = getattr(item, "role", "")
                if str(getattr(role, "value", role)).lower().split(".")[-1] == "user":
                    content = getattr(item, "content", "")
                    if isinstance(content, str): user_texts.append(content)
        supplied = " ".join(user_texts).casefold()
        for task in tasks if isinstance(tasks, list) else []:
            if not isinstance(task, dict): raise ValueError("Некорректная задача")
            name, minutes = task.get("name"), task.get("minutes")
            if not isinstance(name, str) or name.casefold() not in supplied: raise ValueError("Название задачи не подтверждено сообщением пользователя")
            if type(minutes) is not int or not re.search(rf"(?<!\\d){minutes}(?!\\d)", supplied): raise ValueError("Количество минут не подтверждено сообщением пользователя")
        return "cleaning_time", cleaning_time(tasks), []
    raise ValueError("Выбран неизвестный инструмент")
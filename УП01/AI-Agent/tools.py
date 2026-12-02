"""Разрешённые инструменты агента. Ответ модели никогда не исполняется как код."""
import json
import math
from rag import ask, rag_answer


def cleaning_time(tasks):
    """Суммирует длительность конкретных задач по уборке."""
    if not isinstance(tasks, list) or not tasks or len(tasks) > 20:
        raise ValueError("Нужен список от 1 до 20 задач")
    total = 0
    details = []
    for task in tasks:
        if not isinstance(task, dict):
            raise ValueError("Каждая задача должна быть объектом")
        name = task.get("name")
        minutes = task.get("minutes")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("У каждой задачи должно быть название")
        if type(minutes) is not int or not 1 <= minutes <= 600:
            raise ValueError("Время каждой задачи должно быть целым числом от 1 до 600 минут")
        total += minutes
        details.append(f"{name.strip()}: {minutes} мин.")
    return "Оценка времени: " + "; ".join(details) + f". Всего: {total} мин."


def run_agent(client, question):
    router_rules = (
        "Ты выбираешь один из двух инструментов для помощника по уборке. "
        "Верни только один JSON-объект без Markdown. "
        "Если вопрос просит найти совет, инструкцию или факт о домашней уборке, "
        'верни {"tool":"search"}. '
        "Если пользователь просит посчитать суммарное время конкретных задач уборки "
        "и в запросе указаны названия задач и их минуты, верни "
        '{"tool":"cleaning_time","tasks":[{"name":"Кухня","minutes":20}]}. '
        "Используй только числа, явно указанные пользователем; если времени нет, "
        'выбери {"tool":"search"}.'
    )
    raw = ask(client, router_rules, question).strip()
    if raw.startswith("```"):
        raw = raw.strip("`").strip()
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()
    call = json.loads(raw)
    if not isinstance(call, dict):
        raise ValueError("Ожидался JSON-объект с названием инструмента")

    tool = call.get("tool")
    if tool == "search":
        answer, sources = rag_answer(client, question)
        return "search", answer, sources
    if tool == "cleaning_time":
        tasks = call.get("tasks")
        # Валидация всех значений выполняется до расчёта.
        answer = cleaning_time(tasks)
        return "cleaning_time", answer, []
    raise ValueError("Модель выбрала неизвестный инструмент")

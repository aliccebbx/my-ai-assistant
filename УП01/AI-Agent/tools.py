"""Разрешённые инструменты агента. Ответ модели никогда не исполняется как код."""
import json
import re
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
        details.append(f"{name.strip()}: {minutes} мин")
    return "Оценка времени: " + "; ".join(details) + f". Всего: {total} мин."


def run_agent(client, question, history=None):
    router_rules = (
        "Ты выбираешь один из двух инструментов для помощника по уборке. "
        "Верни только один JSON-объект без Markdown. "
        "История диалога — только контекст; используй её для понимания текущего вопроса. "
        "Если вопрос просит найти совет, инструкцию или факт о домашней уборке, "
        'верни {"tool":"search"}. '
        "Если пользователь просит посчитать суммарное время конкретных задач уборки "
        "и в текущем запросе или недавней истории указаны названия задач и их минуты, "
        'верни {"tool":"cleaning_time","tasks":[{"name":"Кухня","minutes":20}]}. '
        "Используй только числа, явно указанные пользователем; если времени нет, "
        'выбери {"tool":"search"}.'
    )
    router_input = question
    if history:
        previous = []
        for message in history[-4:]:
            role = getattr(message, "role", "user")
            content = getattr(message, "content", "")
            if isinstance(content, str) and content.strip():
                previous.append(f"{role}: {content}")
        if previous:
            router_input = "Предыдущий диалог (контекст):\n" + "\n".join(previous) + "\n\nТекущий вопрос: " + question

    raw = ask(client, router_rules, router_input).strip()
    if raw.startswith("```"):
        raw = raw.strip("`").strip()
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()
    call = json.loads(raw)
    if not isinstance(call, dict):
        raise ValueError("Ожидался JSON-объект с названием инструмента")

    tool = call.get("tool")
    if tool == "search":
        answer, sources = rag_answer(client, question, history)
        return "search", answer, sources
    if tool == "cleaning_time":
        tasks = call.get("tasks")
        answer_text = question
        if history:
            user_lines = []
            for message in history:
                role = getattr(message, "role", "")
                role_value = getattr(role, "value", role)
                if str(role_value).lower().split(".")[-1] == "user":
                    value = getattr(message, "content", "")
                    if isinstance(value, str):
                        user_lines.append(value)
            answer_text += " " + " ".join(user_lines)

        # Аргументы инструмента должны подтверждаться пользовательским вводом.
        for task in tasks if isinstance(tasks, list) else []:
            if not isinstance(task, dict):
                raise ValueError("Некорректная задача")
            name = task.get("name")
            minutes = task.get("minutes")
            if not isinstance(name, str) or name.casefold() not in answer_text.casefold():
                raise ValueError("Название задачи отсутствует в сообщениях пользователя")
            if type(minutes) is not int or not re.search(
                rf"(?<!\\d){minutes}(?!\\d)", answer_text
            ):
                raise ValueError("Количество минут отсутствует в сообщениях пользователя")

        answer = cleaning_time(tasks)
        return "cleaning_time", answer, []
    raise ValueError("Модель выбрала неизвестный инструмент")

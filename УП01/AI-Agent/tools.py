import json
import math
from rag import ask, rag_answer


def room_time(rooms, minutes=30):
    return round(rooms * minutes, 1)


def run_agent(client, question, history=None):
    rules = (
        'Выбери инструмент по вопросу пользователя. '
        'Если вопрос связан с расчётом времени уборки комнат '
        'и в нём указано количество комнат, используй room_time. '
        'Извлекай число комнат точно таким, каким его указал пользователь, '
        'в том числе если оно отрицательное или равно нулю. '
        'Не исправляй и не меняй число. '
        'Формат: {"tool":"room_time","rooms":ЧИСЛО}. '
        'Для остальных вопросов используй {"tool":"search"}. '
        'Верни только JSON без Markdown.'
    )

    call = json.loads(ask(client, rules, question, history=history))

    if not isinstance(call, dict):
        raise ValueError("Ожидался объект JSON")

    if call.get("tool") == "search":
        answer, sources = rag_answer(client, question, history=history)
        return "search", answer, sources

    if call.get("tool") == "room_time":
        rooms = call.get("rooms")

        if type(rooms) not in (int, float) or not math.isfinite(rooms) \
                or not 0 < rooms <= 50:
            raise ValueError("Некорректное число комнат")

        return "room_time", str(room_time(rooms)) + " минут", []

    raise ValueError("Неизвестный инструмент")
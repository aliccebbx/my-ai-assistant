from gigachat.models import ChatCompletionRequest, ChatMessage
from store import search
from prompts import SYSTEM_PROMPT


def ask(client, system, question, history=None):
    messages = [ChatMessage(role="system", content=system)]
    if history:
        messages.extend(history[-4:])
    messages.append(ChatMessage(role="user", content=question))
    request = ChatCompletionRequest(messages=messages)
    response = client.chat.create(request)
    return response.messages[0].content[0].text


def message_text(message):
    content = message.content
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                parts.append(str(item.get("text", "")))
            else:
                parts.append(str(getattr(item, "text", "")))
        return " ".join(part for part in parts if part)
    return ""


def rag_answer(client, question, history=None):
    # Для короткого уточнения учитываем последние вопросы пользователя при поиске.
    previous_questions = []
    if history:
        previous_questions = [
            message_text(message) for message in history
            if message.role == "user"
        ][-2:]
    search_question = " ".join(
        part for part in previous_questions + [question]
        if isinstance(part, str) and part
    )
    hits = search(search_question)

    if not hits or hits[0][0] < 0.15:
        return "В базе знаний нет достаточной информации для ответа.", []

    context = "\n".join(
        f"[{source}] {content}"
        for score, source, content in hits
    )

    rules = (
        "\nОтвечай на текущий вопрос с учётом предыдущего диалога, "
        "но факты о бытовых правилах бери только из контекста базы знаний. "
        "Не добавляй факты, которых нет в контексте. "
        "Если информации недостаточно, сообщи об этом. "
        "Укажи источники."
    )

    answer = ask(
        client,
        SYSTEM_PROMPT + rules,
        f"Текущий вопрос: {question}\nКонтекст базы знаний:\n{context}",
        history=history
    )

    return answer, list(dict.fromkeys(
        source for score, source, content in hits
    ))

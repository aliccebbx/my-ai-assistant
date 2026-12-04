from gigachat.models import ChatCompletionRequest, ChatMessage
from store import search
from prompts import SYSTEM_PROMPT


def ask(client, system, question):
    request = ChatCompletionRequest(messages=[
        ChatMessage(role="system", content=system),
        ChatMessage(role="user", content=question)
    ])
    response = client.chat.create(request)
    return response.messages[0].content[0].text
    
def rag_answer(client, question):
    hits = search(question)

    if not hits or hits[0][0] < 0.15:
        return "В базе знаний нет достаточной информации для ответа.", []

    # Проверяем совпадение основных слов вопроса с найденным контекстом
    question_words = {
        word.lower() for word in question.split()
        if len(word) > 3
    }

    context = "\n".join(
        f"[{source}] {content}"
        for score, source, content in hits
    )

    context_words = {
        word.lower() for word in context.split()
        if len(word) > 3
    }

    common_words = question_words & context_words

    if len(common_words) < 2:
        return "В базе знаний нет достаточной информации для ответа.", []

    rules = (
        "\nОтвечай только по данным контекста. "
        "Не добавляй факты, которых нет в контексте. "
        "Если информации недостаточно, сообщи об этом. "
        "Укажи источники."
    )

    answer = ask(
        client,
        SYSTEM_PROMPT + rules,
        f"Вопрос: {question}\nКонтекст:\n{context}"
    )

    return answer, list(dict.fromkeys(
        source for score, source, content in hits
    ))
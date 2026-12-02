"""Локальная база знаний и поиск TF-IDF для ИИ-помощника."""
import json
import math
import re
import sqlite3
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT / "knowledge_base.db"
KNOWLEDGE = ROOT / "knowledge"
MODEL = "tf-idf-v1"


def words(text):
    return re.findall(r"\w+", text.lower(), flags=re.UNICODE)


def weights(texts):
    document_frequency = Counter()
    for text in texts:
        document_frequency.update(set(words(text)))
    total = len(texts)
    return {
        word: 1.0 + math.log((1 + total) / (1 + count))
        for word, count in document_frequency.items()
    }


def vector(text, idf):
    counts = Counter(words(text))
    return {
        word: count * idf[word]
        for word, count in counts.items()
        if word in idf
    }


def build():
    parts = []
    for path in sorted(KNOWLEDGE.glob("*.txt")):
        tokens = path.read_text(encoding="utf-8").split()
        for start in range(0, len(tokens), 60):
            fragment = " ".join(tokens[start:start + 80]).strip()
            if fragment:
                source = f"{path.name}#{start // 60 + 1}"
                parts.append((source, fragment))

    if not parts:
        raise ValueError("В папке knowledge нет непустых TXT-документов")

    idf = weights([content for _, content in parts])
    rows = [
        (source, content, json.dumps(vector(content, idf), ensure_ascii=False), MODEL)
        for source, content in parts
    ]

    with sqlite3.connect(str(DB)) as db:
        db.execute(
            """CREATE TABLE IF NOT EXISTS chunks (
                id INTEGER PRIMARY KEY,
                source TEXT NOT NULL UNIQUE,
                content TEXT NOT NULL,
                embedding TEXT NOT NULL,
                model TEXT NOT NULL
            )"""
        )
        db.execute("DELETE FROM chunks")
        db.executemany(
            "INSERT INTO chunks (source, content, embedding, model) VALUES (?, ?, ?, ?)",
            rows,
        )
    print("Записано фрагментов:", len(rows))


def cosine(left, right):
    left_norm = math.sqrt(sum(value * value for value in left.values()))
    right_norm = math.sqrt(sum(value * value for value in right.values()))
    denominator = left_norm * right_norm
    if denominator == 0:
        return 0.0
    dot = sum(value * right.get(word, 0.0) for word, value in left.items())
    return dot / denominator


def search(question, k=3):
    with sqlite3.connect(str(DB)) as db:
        rows = db.execute(
            "SELECT source, content, embedding FROM chunks WHERE model = ?",
            (MODEL,),
        ).fetchall()

    if not rows:
        return []

    idf = weights([content for _, content, _ in rows])
    query_vector = vector(question, idf)
    hits = [
        (cosine(query_vector, json.loads(embedding)), source, content)
        for source, content, embedding in rows
    ]
    return sorted(
        (hit for hit in hits if hit[0] > 0),
        key=lambda hit: hit[0],
        reverse=True,
    )[:k]


if __name__ == "__main__":
    build()
    question = input("Вопрос для проверки поиска: ").strip()
    for score, source, content in search(question):
        print(round(score, 3), source, content[:180])

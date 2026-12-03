"""SQLite-база знаний и локальный поиск TF-IDF для ИИ-помощника."""
import json, math, re, sqlite3
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT / "data" / "knowledge_base.db"
KNOWLEDGE = ROOT / "knowledge"
MODEL = "tf-idf-v1"

def words(text):
    return re.findall(r"\w+", text.lower(), flags=re.UNICODE)

def weights(texts):
    frequency = Counter()
    for text in texts:
        frequency.update(set(words(text)))
    total = len(texts)
    return {word: 1.0 + math.log((1 + total) / (1 + count)) for word, count in frequency.items()}

def vector(text, idf):
    counts = Counter(words(text))
    return {word: count * idf[word] for word, count in counts.items() if word in idf}

def connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(str(DB))

def build():
    parts = []
    for path in sorted(KNOWLEDGE.glob("*.txt")):
        tokens = path.read_text(encoding="utf-8").split()
        for start in range(0, len(tokens), 60):
            content = " ".join(tokens[start:start + 80]).strip()
            if content:
                parts.append((f"{path.name}#{start // 60 + 1}", content))
    if not parts:
        raise ValueError("В папке knowledge нет непустых TXT-документов")
    idf = weights([content for _, content in parts])
    rows = [(source, content, json.dumps(vector(content, idf), ensure_ascii=False), MODEL) for source, content in parts]
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS chunks (id INTEGER PRIMARY KEY, source TEXT NOT NULL UNIQUE, content TEXT NOT NULL, embedding TEXT NOT NULL, model TEXT NOT NULL)""")
        db.execute("DELETE FROM chunks")
        db.executemany("INSERT INTO chunks (source, content, embedding, model) VALUES (?, ?, ?, ?)", rows)
    return len(rows)

def cosine(left, right):
    nl = math.sqrt(sum(v * v for v in left.values()))
    nr = math.sqrt(sum(v * v for v in right.values()))
    if not nl or not nr: return 0.0
    return sum(v * right.get(k, 0.0) for k, v in left.items()) / (nl * nr)

def search(question, limit=3):
    with connect() as db:
        rows = db.execute("SELECT source, content, embedding FROM chunks WHERE model = ?", (MODEL,)).fetchall()
    if not rows: return []
    idf = weights([content for _, content, _ in rows])
    query = vector(question, idf)
    ranked = [(cosine(query, json.loads(embedding)), source, content) for source, content, embedding in rows]
    return sorted((hit for hit in ranked if hit[0] > 0), key=lambda hit: hit[0], reverse=True)[:limit]

if __name__ == "__main__":
    count = build()
    print(f"База знаний обновлена. Фрагментов: {count}")
    question = input("Введите запрос для проверки поиска: ").strip()
    for score, source, content in search(question): print(f"{score:.3f} | {source} | {content[:200]}")
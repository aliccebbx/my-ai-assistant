import json
import math
import re
import sqlite3
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT / "knowledge_base.db"
MODEL = "tf-idf-v1"

def words(text):
    return re.findall(r"\w+", text.lower())

def weights(texts):
    counts = Counter()
    for text in texts:
        counts.update(set(words(text)))
    return {w: 1 + math.log((1 + len(texts))/(1 + n))
            for w, n in counts.items()}

def vector(text, idf):
    counts = Counter(words(text))
    return {w: n * idf[w] for w, n in counts.items()
            if w in idf}

def build():
    parts = []
    for path in sorted((ROOT / "knowledge").glob("*.txt")):
        tokens = path.read_text(encoding="utf-8").split()
        for start in range(0, len(tokens), 60):
            text = " ".join(tokens[start:start + 80])
            parts.append((f"{path.name}#{start//60+1}", text))
    if not parts:
        raise ValueError("Нет документов")
    idf = weights([t for s, t in parts])
    rows = [(s, t, json.dumps(vector(t, idf),
             ensure_ascii=False), MODEL) for s, t in parts]
    with sqlite3.connect(str(DB)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS chunks ("
            "id INTEGER PRIMARY KEY, source TEXT NOT NULL UNIQUE, "
            "content TEXT NOT NULL, embedding TEXT NOT NULL, "
            "model TEXT NOT NULL)")
        db.execute("DELETE FROM chunks")
        db.executemany("INSERT INTO chunks "
            "(source,content,embedding,model) VALUES (?,?,?,?)", rows)
    print("Записано фрагментов:", len(rows))

def cosine(a, b):
    norm = math.sqrt(sum(x*x for x in a.values()) *
                     sum(y*y for y in b.values()))
    return sum(x*b.get(w, 0) for w,x in a.items())/norm if norm else 0.0

def search(question, k=3):
    with sqlite3.connect(str(DB)) as db:
        rows = db.execute("SELECT source,content,embedding "
                          "FROM chunks WHERE model=?", (MODEL,)).fetchall()
    q = vector(question, weights([t for s,t,v in rows]))
    hits = [(cosine(q,json.loads(v)), s,t) for s,t,v in rows]
    return sorted([h for h in hits if h[0] > 0], reverse=True)[:k]

if __name__ == "__main__":
    build()
    for score, source, text in search(input("Вопрос: ")):
        print(round(score, 3), source, text[:120])

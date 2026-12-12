import math
import re
from collections import Counter
from dataclasses import dataclass


@dataclass
class Chunk:
    doc: str
    text: str
    index: int


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z]+", text.lower())


class Library:
    def __init__(self):
        self.chunks: list[Chunk] = []

    def add_document(self, name: str, text: str) -> int:
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
        start = len(self.chunks)
        for i, para in enumerate(paragraphs):
            self.chunks.append(Chunk(doc=name, text=para, index=start + i))
        return len(paragraphs)

    def search(self, query: str, k: int = 3) -> list[Chunk]:
        if not self.chunks:
            return []
        q_tokens = Counter(_tokens(query))
        if not q_tokens:
            return []
        scores = []
        for chunk in self.chunks:
            c_tokens = Counter(_tokens(chunk.text))
            overlap = sum((q_tokens & c_tokens).values())
            idf = sum(
                1.0 / (1 + sum(w in _tokens(c.text) for c in self.chunks))
                for w in q_tokens
            )
            scores.append((overlap * idf / math.sqrt(len(c_tokens) + 1), chunk))
        scores.sort(key=lambda s: s[0], reverse=True)
        return [c for score, c in scores[:k] if score > 0]

    def grounded_answer(self, role: str, query: str, k: int = 3) -> str:
        hits = self.search(query, k)
        if not hits:
            return f"[{role}] No grounding found in the library for: {query!r}"
        evidence = " | ".join(f"({c.doc}#{c.index})" for c in hits)
        summary = " ".join(c.text for c in hits)
        return f"[{role}] Grounded in {evidence}: {summary}"

"""Retrieval + generation core for the PLC Alarm Assistant.

Pipeline:
  1. Load alarm list (CSV) and maintenance manuals (Markdown) into small chunks.
  2. Retrieve the most relevant chunks with BM25 (keyword search, no API needed).
  3. Send the question + retrieved chunks to an LLM with instructions to answer
     only from the context and cite the source of each fact.
"""

import csv
import os
import re
from dataclasses import dataclass
from pathlib import Path

from rank_bm25 import BM25Okapi

DATA_DIR = Path(__file__).parent / "data"


@dataclass
class Chunk:
    source: str  # e.g. "alarms.csv#A205" or "recovery_procedures.md#E-stop recovery"
    text: str


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def load_chunks(data_dir: Path = DATA_DIR) -> list[Chunk]:
    chunks: list[Chunk] = []

    # One chunk per alarm row
    with open(data_dir / "alarms.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            text = (
                f"Alarm {row['code']} ({row['station']}): {row['message']}. "
                f"Likely causes: {row['likely_causes']}. Actions: {row['actions']}"
            )
            chunks.append(Chunk(source=f"alarms.csv#{row['code']}", text=text))

    # One chunk per "## Section" of each manual
    for md in sorted((data_dir / "manual").glob("*.md")):
        for section in re.split(r"\n(?=## )", md.read_text(encoding="utf-8")):
            lines = section.strip().splitlines()
            if not lines or not lines[0].startswith("## "):
                continue
            title = lines[0][3:].strip()
            body = " ".join(l.strip("- ").strip() for l in lines[1:] if l.strip())
            chunks.append(Chunk(source=f"{md.name}#{title}", text=f"{title}: {body}"))

    return chunks


class Retriever:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.bm25 = BM25Okapi([tokenize(c.text + " " + c.source) for c in chunks])

    def search(self, query: str, k: int = 4) -> list[Chunk]:
        scores = self.bm25.get_scores(tokenize(query))
        ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        return [self.chunks[i] for i in ranked[:k] if scores[i] > 0]


SYSTEM_PROMPT = """You are a maintenance assistant for an automated semiconductor test handler.
Answer the technician's question using ONLY the context provided.
Rules:
- Give short, numbered steps a technician can follow on the shop floor.
- After each fact, cite its source in square brackets, e.g. [alarms.csv#A205].
- If the context does not contain the answer, say "I don't have that in the manual" and suggest who to ask. Do not guess.
- Never suggest bypassing safety interlocks."""


def build_prompt(question: str, context: list[Chunk]) -> str:
    ctx = "\n\n".join(f"[{c.source}]\n{c.text}" for c in context)
    return f"Context:\n{ctx}\n\nQuestion: {question}"


def generate(question: str, context: list[Chunk]) -> str:
    """Call the configured LLM provider. Set LLM_PROVIDER=anthropic or openai."""
    provider = os.getenv("LLM_PROVIDER", "anthropic").lower()
    prompt = build_prompt(question, context)

    if provider == "anthropic":
        import anthropic

        client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
        resp = client.messages.create(
            model=os.getenv("LLM_MODEL", "claude-haiku-5-5"),
            max_tokens=600,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        # Join only the text blocks: the reply can also contain other block types (e.g. thinking)
        return "".join(b.text for b in resp.content if b.type == "text")

    if provider == "openai":
        from openai import OpenAI

        client = OpenAI()  # reads OPENAI_API_KEY
        resp = client.chat.completions.create(
            model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
            max_tokens=600,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        )
        return resp.choices[0].message.content

    raise ValueError(f"Unknown LLM_PROVIDER: {provider}")


def answer(question: str, retriever: Retriever, k: int = 4) -> tuple[str, list[Chunk]]:
    context = retriever.search(question, k=k)
    if not context:
        return "I don't have that in the manual. Please ask the equipment engineer.", []
    return generate(question, context), context

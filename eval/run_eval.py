"""Evaluate the assistant.

  python eval/run_eval.py            # retrieval only (no API key needed)
  python eval/run_eval.py --llm      # also checks the LLM answer cites the right source

Metrics:
  hit@1 / hit@4 : expected source is the top result / in the top 4 retrieved chunks
  cited         : LLM answer contains the expected source tag in [brackets]
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dotenv import load_dotenv  # noqa: E402

from rag import Retriever, answer, load_chunks  # noqa: E402


def main() -> None:
    use_llm = "--llm" in sys.argv
    if use_llm:
        load_dotenv()
    retriever = Retriever(load_chunks())
    cases = [json.loads(l) for l in open(Path(__file__).parent / "questions.jsonl") if l.strip()]

    hit1 = hit4 = cited = 0
    for case in cases:
        results = [c.source for c in retriever.search(case["question"], k=4)]
        h1 = bool(results) and results[0] == case["expected_source"]
        h4 = case["expected_source"] in results
        hit1 += h1
        hit4 += h4
        line = f"{'OK ' if h4 else 'MISS'} {case['question'][:55]:<55} top={results[0] if results else '-'}"
        if use_llm:
            reply, _ = answer(case["question"], retriever)
            c = f"[{case['expected_source']}]" in reply
            cited += c
            line += f"  cited={'yes' if c else 'no'}"
        print(line)

    n = len(cases)
    print(f"\nhit@1: {hit1}/{n} ({hit1 / n:.0%})   hit@4: {hit4}/{n} ({hit4 / n:.0%})")
    if use_llm:
        print(f"answers citing correct source: {cited}/{n} ({cited / n:.0%})")


if __name__ == "__main__":
    main()

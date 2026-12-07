# PLC Alarm Assistant

A retrieval-augmented (RAG) chatbot that helps shop-floor technicians fix machine alarms on an automated semiconductor test handler. A technician types a question like *"A205 keeps coming after E-stop, what should I check?"*. The assistant searches the alarm list and maintenance manual, then an LLM writes short numbered steps and cites the source of every fact.

> All data in `data/` is **sample data written for this demo**. It is not from any employer or customer.

## Why
On a handler line, alarm troubleshooting knowledge sits in PDFs, Excel alarm lists and senior engineers' heads. New technicians wait for help, and the machine stays down. This tool gives a grounded first answer in seconds and refuses to guess when the manual doesn't cover the question.

## How it works
```
question ──► BM25 retrieval over alarm list + manual sections (top 4 chunks)
         ──► LLM (Claude or OpenAI) with a strict prompt: answer only from context, cite [source], never bypass safety
         ──► answer + expandable list of retrieved sources (Streamlit UI)
```
- `rag.py` – chunking, retrieval, prompt, and LLM call (supports Anthropic and OpenAI)
- `app.py` – Streamlit chat interface
- `eval/` – test questions with the expected source, and a script that measures retrieval and citation accuracy

## Run it
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # then paste your API key
streamlit run app.py
```

## Evaluation
```bash
python eval/run_eval.py         # retrieval only, no API key needed
python eval/run_eval.py --llm   # also checks the answer cites the right source
```
Current retrieval result on 12 test questions (BM25 keyword search):

| Metric | Score |
|---|---|
| hit@1 | 8/12 (67%) |
| hit@4 | 11/12 (92%) |

**Known weakness:** keyword search misses questions phrased differently from the manual (e.g. *"What should I clean every day?"* does not match the "Daily" section). Next step: add embedding-based (vector) search and combine it with BM25 (hybrid retrieval), then compare the scores.

## Roadmap
- [ ] Hybrid retrieval (BM25 + embeddings in a vector store such as Chroma)
- [ ] Load real alarm lists exported from KV STUDIO / HMI as CSV
- [ ] Log questions and answers to track cost, latency and unanswered questions

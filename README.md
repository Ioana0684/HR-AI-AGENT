# HR AI Agent (WIP)

AI-powered HR assistant for screening candidate CVs based on a job description.

This project explores building an end-to-end CV screening pipeline using LLMs,
embeddings, and vector search. It focuses on reasoning, scoring, and structured
JSON output rather than UI or enterprise integrations.

⚠️ **Work in progress** – built and tested on limited local hardware.

---

## ✨ Features

- CV ingestion from PDF files
- Text chunking and embeddings
- Vector-based retrieval of relevant CV sections
- LLM-based candidate evaluation
- Structured JSON output:
  - match score
  - strengths
  - gaps
  - recommendation
  - recruiter notes
- FastAPI backend with Swagger UI

---

## 🧠 High-level flow

1. Upload / store CVs in the `data/` folder
2. Build a vector index from CV content
3. Receive a job description
4. Retrieve relevant CV fragments
5. Use an LLM to evaluate candidate fit
6. Return a structured JSON response

---

## 🛠️ Tech stack

- Python 3.13
- FastAPI
- LlamaIndex
- Ollama (local LLM & embeddings)
- Pydantic
- PDF parsing

---

## 🚧 Current status

- The core pipeline is implemented and functional
- Some edge cases may cause:
  - timeouts on low-resource machines
  - non-strict JSON output from local LLMs
- Error handling and performance tuning are ongoing

This repository is intended as a **learning project and technical prototype**.

---

## ▶️ Running locally (experimental)

```bash
uvicorn app.main:app --reload

http://127.0.0.1:8000/docs

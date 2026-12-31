# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

A company-regulations chatbot (사내 규정 도우미): FastAPI backend, Streamlit UI, OpenAI via LangChain. It is also a step-by-step course repo. Code comments, prompts, log messages, error messages and the README are in Korean; follow that convention, including the `# path/to/file.py` header comment at the top of files.

## Commands

Run everything from the repo root: `data/` and `evals/` paths are relative to the working directory.

```powershell
uv sync                                    # install; also copy .env.example to .env and set OPENAI_API_KEY
uv run uvicorn app.main:app --reload       # server, http://127.0.0.1:8000/docs
uv run streamlit run ui.py                 # UI, http://127.0.0.1:8501 (needs the server running)

uv run pytest tests/test_graders.py        # offline tests, no API key needed
uv run pytest tests/test_graders.py -k injection   # a single test or subset
uv run pytest                              # ALSO runs tests/test_eval.py, which calls the real LLM and costs money

uv run python -m evals.run_eval --runs 3 --label NAME          # --with-rules stuffs all of data/regulations.txt into items without context
uv run python -m evals.compare evals/results/A.json evals/results/B.json

uv run python -m step03.split_articles     # run lesson scripts as modules so `app` is importable
```

No linter or formatter is configured. `main.py` at the root is the unused `uv init` stub; the server entry point is `app/main.py`.

## Architecture

**Request flow** (`app/routers/chat.py`): `ui.py` talks to the server over HTTP only. `POST /chat` validates the input (`app/models.py`, which also rejects messages containing sensitive words), loads the conversation from `data/conversations/{session_id}.json`, trims it to `HISTORY_TOKEN_BUDGET` (`app/history.py`), calls `generate_answer`, then applies the guards. The full history is saved; only the copy sent to the model is trimmed. Session IDs become file names, so every endpoint must validate them against `SESSION_ID_PATTERN`.

**LLM layer**: `app/llm.py` returns a structured `ChatAnswer` (`app/schemas.py`) plus token usage, and turns provider and parsing failures into `LLMError` (the router maps it to 503). The `Field(description=...)` texts in the schema are part of what the model sees, so editing them changes behavior. Settings come from env vars through `app/config.py`.

**Guards** (`app/guards.py`): only `leaks_prompt` changes the response (it swaps in a blocked answer). Injection detection and `check_answer` just log warnings. The same `check_answer` is reused by the eval's rule grader, so changing it changes eval scores.

**Prompts**: `prompts/*.md`, loaded by `load_prompt(name, **values)`, which fills `{{key}}` slots and raises if any remain. `SYSTEM_PROMPT` is built once at import time.

**RAG is not wired into the chat yet**: `app/rag/` loads txt/pdf/hwp/docx into LangChain `Document`s (`load_document`) and chunks them one article (제n조) per chunk (`split_by_article`), but only `step03/` scripts use it. The live `/chat` sends no regulation text, so it mostly answers that it cannot find the rule. `grounded.md` (regulations injected into the system prompt) is used by the eval and lesson scripts only.

**Evals** (`evals/`): each item in `dataset.jsonl` goes through three stages: schema, rule graders (`graders.py`), then an LLM judge (`app/judge.py`, same model with `JUDGE_EFFORT`). A failure stops the later stages. The generator, rule check and judge must all see the same `context`. `graders.py` imports the judge lazily so that rule-only tests run without an API key; keep it that way. The score history by version is kept in the README table.

## Other directories

`step01/`–`step03/` are lesson scripts, kept as a record of earlier chapters. Some older ones import names that no longer exist in `app/`, so do not treat them as callers that must keep working. `app/routers/memos.py` (in-memory CRUD) and `app/chat_utils.py` are practice code outside the chatbot.

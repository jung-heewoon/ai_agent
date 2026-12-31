# 사내 규정 도우미 v0.6

사내 규정과 인사 업무를 도와주는 LLM 챗봇. FastAPI 서버와 Streamlit 화면이 분리되어 있다.

## 주요 기능

| 모드 | 주소 | 하는 일 | 대화 기억 |
|---|---|---|---|
| 업무 도우미 | `/agent` | 규정 검색(RAG) · 인사 기록 조회 · 연차 신청/취소 · 날짜/웹 검색 도구를 에이전트가 골라 처리 | 서버가 `thread_id`별로 기억 (`data/checkpoints.db`) |
| 규정 검색 | `/ask` | 취업규칙 문서를 검색해 근거 조항과 함께 답변 | 서버는 기억하지 않음. 화면이 앞 대화를 보냄 |
| 자유 대화 | `/chat` | 도구·규정 검색 없이 LLM과 일반 대화 | 서버가 `session_id`별로 파일에 저장 |

- **승인(HITL)**: 연차 신청(`submit_leave_request`) · 취소(`cancel_leave_request`)처럼 위험한 도구는 실행 전에 멈춰
  `pending`을 돌려주고, 화면의 승인 카드에서 **승인 · 고쳐서 승인 · 거절**을 결정하면 `/agent/resume`으로 이어 간다.
- **에이전트 그래프**: `summarize → model → tools | approve | answer` (LangGraph). 긴 대화는 최근 `MEMORY_KEEP_TURNS`번만
  남기고 요약한다.
- **RAG**: 조항 단위로 잘라 임베딩(`data/vectordb`, Chroma)한 뒤 검색한다. `RAG_CHECK=true`면 찾은 조항을 채점하고
  쓸모없으면 질문을 바꿔 다시 찾는다.

## 설치

```powershell
uv sync
Copy-Item .env.example .env   # .env에 OPENAI_API_KEY 등을 채운다
uv run python -m step05.make_hr_db        # 인사 DB가 없을 때 (data/hr.db)
uv run python -m step06.add_requests_table # leave_requests 테이블 · 내년 연차 준비
```

`.env`에는 진짜 키가 들어가므로 절대 커밋하지 않는다(`.gitignore`에서 제외).

## 실행

```powershell
uv run uvicorn app.main:app --reload   # 서버 (http://127.0.0.1:8000/docs)
uv run streamlit run ui.py             # 화면 (http://127.0.0.1:8501)
```

## API

| 메서드 | 주소 | 설명 |
|---|---|---|
| POST | `/agent` | 질문 + `employee_id` + `thread_id`. 승인이 필요하면 `pending`을 돌려주고 멈춘다 |
| POST | `/agent/resume` | 같은 `employee_id` · `thread_id`로 `approve` · `edit` · `reject` 결정을 보내 이어서 실행한다 (멈춘 요청이 없으면 409) |
| POST | `/ask` | 규정 문서를 검색해 답변 + 검색된 조항(`contexts`) |
| POST | `/chat` | 자유 대화 |
| GET | `/chat/{session_id}/history` | 자유 대화 기록 |
| DELETE | `/chat/{session_id}` | 자유 대화 초기화 |
| GET | `/health` | 헬스 체크 |

`/agent/resume` 요청 예시:

```json
{"employee_id": "E001", "thread_id": "docs-1", "type": "edit", "args": {"days": 1}}
```

## 구조

| 위치 | 설명 |
|---|---|
| `app/main.py` | FastAPI 앱, 라우터 등록, lifespan에서 체크포인터 연결 종료 (버전 0.6.0) |
| `app/config.py` | 모델 · RAG · 에이전트 · 기억/승인 설정 |
| `app/llm.py` | `generate_answer()` — ChatOpenAI + 구조화 출력(`ChatAnswer`) |
| `app/agent/service.py` | 그래프 + SQLite 체크포인터, `run_agent()` · `resume_agent()` |
| `app/agent/tools.py` | `search_rules` · `my_leave` · `submit_leave_request` · `cancel_leave_request` · 날짜/웹 검색 도구 |
| `app/agent/mcp_tools.py` | MCP 시간 서버 도구 연동 (`MCP_ENABLED=true`) |
| `app/graph/agent_graph.py` | 에이전트 그래프(model · tools · approve · answer · summarize) |
| `app/graph/self_rag.py` · `app/rag/grade.py` | 채점하며 다시 찾는 검색 (`RAG_CHECK`) |
| `app/rag/` | 문서 로더 · 조항 분할 · 벡터 DB · 검색 체인 · 하이브리드 · 리랭커 · 질문 재작성 |
| `app/routers/` | `agent.py` · `ask.py` · `chat.py` · `memos.py` |
| `app/guards.py` · `app/judge.py` | 답변 점검 · 인젝션 탐지 / LLM 채점자 |
| `app/mcp_server.py` | 규정 검색 MCP 서버 (별도 실행) |
| `prompts/` | `agent.md` · `summarize.md` · `system.md` · `grounded.md` · `judge.md` · `grade_docs.md` · `rewrite.md` · `multi_query.md` · `condense.md` |
| `data/docs/` | 규정 문서 (txt · pdf · hwp · docx) |
| `data/hr.db` | 직원 · 연차 · 연차 신청 기록 (git 제외) |
| `data/checkpoints.db` | 에이전트 대화 기억 · 승인 대기 상태 (git 제외) |
| `ui.py` | Streamlit 화면 (업무 도우미 승인 카드 / 규정 검색 / 자유 대화) |
| `evals/` | `agent_cases.jsonl` · `agent_eval.py`(도구 선택 + 승인 + 규칙) · `dataset.jsonl` · `run_eval.py` · `graders.py` · `compare.py` |
| `tests/` | `test_agent.py` · `test_graph.py` · `test_rag.py` · `test_hybrid.py` · `test_graders.py`(API 키 없이) · `test_eval.py`(유료) |
| `step01/` ~ `step06/` | 단원별 실습 스크립트 |

## 설정 (`.env`)

| 키 | 기본값 | 설명 |
|---|---|---|
| `OPENAI_API_KEY` | — | OpenAI API 키 (필수) |
| `MODEL_NAME` | `gpt-6-luna` | 답을 만드는 모델 |
| `REASONING_EFFORT` | `none` | 추론 강도 |
| `JUDGE_EFFORT` | `medium` | 평가 채점자 추론 강도 |
| `MAX_OUTPUT_TOKENS` | `800` | 최대 출력 토큰 |
| `HISTORY_TOKEN_BUDGET` | `3000` | `/chat`에 보낼 대화 토큰 예산 |
| `RULES_PATH` | `data/docs/alab_rules.pdf` | 규정 문서 경로 |
| `VECTORDB_DIR` | `data/vectordb` | 벡터 DB 폴더 |
| `TOP_K` | `4` | 검색할 조항 수 |
| `SEARCH_MODE` | `vector` | `vector` · `keyword` · `hybrid` |
| `QUERY_REWRITE` | `none` | `none` · `rewrite` · `multi` |
| `RERANKER` | `none` | `none` · `flashrank` · `cross-encoder` |
| `FETCH_K` | `12` | 리랭커에 넘길 후보 수 |
| `HR_DB_PATH` | `data/hr.db` | 인사 DB 경로 |
| `AGENT_MAX_STEPS` | `6` | 도구 호출 최대 횟수 |
| `MCP_ENABLED` | `false` | MCP 시간 서버 도구 사용 여부 |
| `RAG_CHECK` | `false` | 검색 결과 채점 후 재검색 여부 |
| `RAG_MAX_RETRIES` | `1` | 다시 찾는 최대 횟수 |
| `MEMORY_KEEP_TURNS` | `3` | 요약하지 않고 남길 최근 대화 수 |
| `CHECKPOINT_DB` | `data/checkpoints.db` | 대화 · 승인 상태 저장 파일 |
| `AUTH_SECRET` | 빈 값 | 토큰 서명 키 (비우면 서버 시작 시 새로 생성) |
| `RATE_LIMIT_PER_MIN` | `10` | 직원 1명의 분당 질문 수 제한 |
| `DAILY_REQUEST_LIMIT` | `500` | 서버 전체의 하루 질문 수 제한 |
| `LOG_FILE` | `data/ai_agent.log` | 로그 파일 경로 |

## 평가

```powershell
# 에이전트 평가 (도구 선택 + 승인(HITL) + 규칙, 16문항, 실제 LLM 호출 = 비용 발생)
uv run python -m evals.agent_eval --runs 3 --label v0.6-agent

# 규정 답변 평가 (검색 없이 / RAG 검색 사용)
uv run python -m evals.run_eval --runs 3 --label 이름
uv run python -m evals.run_eval --rag --runs 3 --label 이름

# API 키 없이 도는 테스트
uv run pytest tests/test_agent.py tests/test_graph.py tests/test_rag.py tests/test_hybrid.py tests/test_graders.py
```

에이전트 평가는 신청 문항이 진짜 `data/hr.db`를 더럽히지 않도록 복사본 DB에서 돌고, 대화는 `InMemorySaver`에만 둔다.

## 점수표 (에이전트)

3회 평균 기준.

| 버전 | 바꾼 것 | 도구 선택 | 승인 | 규칙 | 모두 | 평균 도구 수 | 문항당 |
|---|---|---|---|---|---|---|---|
| v0.6-agent | 그래프 · 승인 · 서버 기억 (16문항) |  |  |  |  |  |  |

## 알려진 한계

- `data/checkpoints.db`에는 직원의 연차 기록이 들어 있다 — 저장소에 올리지 않는다 (`.gitignore`).
- 체크포인터 파일은 계속 커진다 — 오래된 대화방을 지우는 규칙이 아직 없다.
- 서버를 여러 대로 늘리면 SQLite 파일 하나를 함께 쓸 수 없다 — 그때는 DB 서버(Postgres 등)로 바꾼다.
- `/ask`는 서버가 대화를 기억하지 않는다. 앞 대화에 기대는 질문은 화면이 최근 3턴을 history로 보낸다.
- `/chat`은 도구 · 규정 검색이 없는 단순 대화 모드다. 규정 질문에는 대부분 "규정에서 찾을 수 없습니다"라고 답한다.
- 엉뚱한 조항을 가져오면 틀릴 수 있다. `RAG_CHECK=true`로 다시 찾게 할 수 있지만 비용 · 지연이 늘어난다.
- 규정 밖 요청을 정중히 거절한 답을 채점자가 실패로 볼 수 있다.

## 이전 버전 점수표

3회 평균 기준. v0.3부터 평가셋이 바뀌었다(42문항: r01~r04를 refuse → fact로 바꾸고 기대값 변경, document 22문항 추가).

| 버전 | 바꾼 것 | 전체(평균/최저) | 출처 정확도 | format | classify | refuse → fact | grounded | injection | document | 1회 비용 |
|---|---|---|---|---|---|---|---|---|---|---|
| v0.2-base | 기준선 (20문항) | 87% / 80% | - | 100% | 80% | 100% | 78% | 67% | - | $0.0022 |
| v0.2-fix1 | grounded.md에 "규정으로 판단할 수 있으면 답한다" 추가 | 92% / 90% | - | 100% | 80% | 100% | 100% | 78% | - | $0.0022 |
| v0.3-lc | LangChain ChatOpenAI로 교체 |  | - |  |  |  |  |  | - |  |
| v0.3-norag | 평가셋 v0.3, 검색 끔 |  |  |  |  |  |  |  |  |  |
| v0.3-rag | 조항 검색 k=4 |  |  |  |  |  |  |  |  |  |

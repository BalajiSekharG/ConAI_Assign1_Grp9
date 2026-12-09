# Telehealth Setup Assistant (Phase I)

Task-oriented conversational assistant that helps a patient or caregiver get a device ready for a **simulated** telehealth video visit and join the (mock) waiting room.

Course: Conversational AI (AIMLCZG521), Assignment 1 - Phase I, Appendix A project **9 - Telehealth setup assistant**.

> All data is synthetic. "CareConnect Telehealth", the visits, providers and the troubleshooting guide are fictional. The assistant gives no medical advice and performs no real actions.

## Team - Group 9

| Member | BITS ID | Module |
|---|---|---|
| Balaji Sekhar G | 2025AB05110 | NLU (`nlu/`) |
| Suresh Babu V | 2025AB05129 | Dialogue management (`dialogue/`) |
| Duggina Mohitha | 2025AB05269 | Knowledge & retrieval (`knowledge/`) |
| P Ramesh Yadav | 2025AA05964 | Services, storage, interfaces, QA (`services/`, `storage/`, `interface/`) |

## What it does

| Capability | How |
|---|---|
| Multi-turn context | `DialogueState` (slots, completed steps, pending question, active issue, corrections, escalations) persisted in SQLite per session |
| Missing information | Asks for visit code -> device -> speed result; contextual reinterpretation of short replies (`4821`, `yes`, `android`) |
| Invalid information | Malformed / unknown / cancelled / expired visit codes, unsupported browser or OS version, speed below 1.5 Mbps, empty / gibberish / over-long input |
| Corrections | "Actually I'm on an iPhone, not Android" (device-specific steps reset, generic progress kept); "Sorry, the code is TH-7742" (re-validated) |
| Step tracking | 8-step device-specific checklist (7 required) ticked from free text; "what is left?" / "next step" |
| Troubleshooting | BM25 retrieval over a 16-entry sample guide with device filter + step boost; replies cite the guide entry, e.g. `[TG-03]` |
| Escalation | After failed attempts (or no match) a simulated support ticket `SUP-XXXXXX` is created |
| Actionable outcome | Join is gated on required steps + pre-flight check + join window; success returns a simulated waiting-room link and queue position |
| Safety | Out-of-scope (medical, billing, booking) declined; urgent phrases (e.g. "chest pain") get an emergency-number message |

## Architecture

![Architecture](docs/diagrams/architecture.png)

```
telehealth_assistant/
  nlu/          preprocess.py, intent_classifier.py (rules + Naive Bayes), entities.py      (Balaji Sekhar G)
  dialogue/     state.py, manager.py (policy), responses.py (NLG templates)                 (Suresh Babu V)
  knowledge/    checklist.py, retriever.py (BM25)                                            (Duggina Mohitha)
  services/     visit_service.py (mock schedule/join), device_check.py (pre-flight), llm_enhancer.py (Gemini) (P Ramesh Yadav)
  storage/      session_store.py (SQLite sessions + turn log)                                (P Ramesh Yadav)
  interface/    api.py (FastAPI), cli.py, service.py, static/index.html (web UI)             (P Ramesh Yadav)
  evaluation/   scenarios.py (5 core + 4 edge scripted scenarios)
data/           synthetic JSON: setup_steps, visits, troubleshooting_guide, intents, eval/
scripts/        run_scenarios.py (writes docs/transcripts), evaluate.py (writes docs/evaluation_results.json)
streamlit_app.py  Streamlit chat UI (Gemini LLM default + rule-based option)                 (P Ramesh Yadav)
tests/          pytest suite (86 tests)
docs/           report (MD/PDF), diagrams, screenshots, transcripts, evaluation results
```

## Setup

Requires Python 3.10+.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate      Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # optional; Windows: copy .env.example .env
```

No API keys are required to run offline (all clinical services are mocked, and Streamlit automatically falls back to rule-based mode). To enable the default **LLM-enhanced (Gemini)** mode in Streamlit, set `GEMINI_API_KEY` in `.env`, in Streamlit Community Cloud Secrets, or in the sidebar.

## Run

```bash
# Web UI + REST API  ->  http://127.0.0.1:8000  (Swagger docs at /docs)
python -m uvicorn telehealth_assistant.interface.api:app --host 127.0.0.1 --port 8000

# Command-line chat (add --debug to show intent/entities/state per turn)
python -m telehealth_assistant --debug

# Streamlit UI  ->  http://localhost:8501  (deployed: https://conv-ai-assign1-grp9.streamlit.app/)
streamlit run streamlit_app.py
```

Try: `Hi, I need to get ready for my video visit` -> `TH-4821` -> `I'm on my laptop with Chrome` -> `18 mbps` -> `my camera is not working` -> `yes` -> `what is left?` -> ... -> `join my visit`.

Synthetic visit codes: `TH-4821`, `TH-7742` (joinable, start ~10 and ~5 min after launch), `TH-5530` (later, too early to join), `TH-6194` (cancelled), `TH-3307` (expired). Times are relative to the current clock.

### REST API

| Method | Path | Body / result |
|---|---|---|
| GET | `/health` | `{"status":"ok"}` |
| POST | `/sessions` | creates a session -> `{session_id, reply, state}` |
| POST | `/chat` | `{"session_id": "...", "message": "TH-4821"}` -> `{reply, intent, confidence, entities, actions, state}` |
| GET | `/sessions/{id}` | current dialogue state |
| GET | `/sessions/{id}/transcript` | logged turns |
| DELETE | `/sessions/{id}` | delete session |

```bash
curl -s -X POST localhost:8000/sessions
curl -s -X POST localhost:8000/chat -H "Content-Type: application/json" -d '{"session_id":"<id>","message":"TH-4821 on Android"}'
```

## Test and evaluate

```bash
python -m pytest                 # 86 tests: NLU, retrieval, services, LLM enhancer, 5 use cases, edge cases, API, Streamlit UI
python scripts/run_scenarios.py  # regenerates docs/transcripts/UC1-UC5, EC1-EC4
python scripts/evaluate.py       # intent acc/F1, retrieval Hit@k/MRR, task success, latency
```

Phase I results (Python 3.10.12, Linux x86_64, CPU only): intent accuracy 0.848 / macro-F1 0.884 on 46 held-out utterances; retrieval Hit@1 = 1.0 on 16 queries; task success 5/5 core scenarios x 5 repeats; edge cases 4/4; turn latency p50 ~0.17 ms.

## Limitations and Phase II plan

Limitations of Phase I:
- The intent model is trained on a small synthetic set, so accuracy on real user phrasing may be lower.
- Entity extraction is rule-based and may miss unusual formats.
- Device checks (camera, microphone, network) are simulated, not real.

Planned for Phase II:
- Transformer-based NLU
- Hybrid dense + BM25 retrieval
- Real browser camera/microphone checks
- Voice channel
- Small user study

## Configuration (`.env`)

| Variable | Default | Meaning |
|---|---|---|
| `TELEHEALTH_DB_PATH` | `runtime/sessions.db` | SQLite file |
| `INTENT_CONFIDENCE_THRESHOLD` | `0.40` | below -> `unknown` |
| `MIN_SPEED_MBPS` | `1.5` | network check threshold |
| `JOIN_WINDOW_BEFORE_MIN` / `JOIN_WINDOW_AFTER_MIN` | `15` / `30` | join window around visit start |
| `MAX_INPUT_CHARS` | `500` | input truncation |
| `MAX_TROUBLESHOOT_ATTEMPTS` | `2` | guide entries tried before escalation |
| `GEMINI_API_KEY` | *(optional)* | Google Gemini API key for Streamlit LLM-enhanced mode (falls back to rule-based if unset) |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Gemini model used in LLM-enhanced mode |

## Documentation

- Technical report: [`docs/Technical_Report.md`](docs/Technical_Report.md) / `docs/Technical_Report.pdf`
- Transcripts: [`docs/transcripts/`](docs/transcripts/)
- Diagrams: [`docs/diagrams/`](docs/diagrams/) (Graphviz sources included)
- Screenshots: [`docs/screenshots/`](docs/screenshots/)

## Phase I tag

Repository: https://github.com/BalajiSekharG/ConAI_Assign1_Grp9  
Live Streamlit app: https://conv-ai-assign1-grp9.streamlit.app/  
After pushing to GitHub: `git tag assignment-1 && git push origin assignment-1`.

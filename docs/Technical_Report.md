<div class="cover" markdown="1">

# Telehealth Setup Assistant

## A Task-Oriented Conversational AI System - Phase I

**Course:** Conversational AI (S1-26_AIMLCZG521) - Assignment 1, Phase I (Implementation-Based Group Assessment)

**Project:** Appendix A, No. 9 - *Telehealth setup assistant*

**Group No.:** 9

| # | Member name | BITS ID | Email | Primary module |
|---|---|---|---|---|
| 1 | Balaji Sekhar G | 2025AB05110 | 2025ab05110@wilp.bits-pilani.ac.in | NLU (preprocessing, intent classifier, entity extraction) |
| 2 | Suresh Babu V | 2025AB05129 | 2025ab05129@wilp.bits-pilani.ac.in | Dialogue state tracking, policy and response generation |
| 3 | Duggina Mohitha | 2025AB05269 | 2025ab05269@wilp.bits-pilani.ac.in | Knowledge base, checklist and troubleshooting retrieval |
| 4 | P Ramesh Yadav | 2025AA05964 | 2025aa05964@wilp.bits-pilani.ac.in | Mock services, persistence, API / CLI / web UI, testing & evaluation |

**GitHub repository (tag `assignment-1`):** [https://github.com/BalajiSekharG/ConAI_Assign1_Grp9](https://github.com/BalajiSekharG/ConAI_Assign1_Grp9)

**Live Streamlit app:** [https://conv-ai-assign1-grp9.streamlit.app/](https://conv-ai-assign1-grp9.streamlit.app/)

**Microsoft Stream demonstration:** [Group9_Video_CovAI_Assignment1.mp4](https://wilpbitspilaniacin0-my.sharepoint.com/:v:/g/personal/2025ab05110_wilp_bits-pilani_ac_in/IQDEcBEuwquURIChTmUjELlYAWBrGlCgpBiBm0f-oHZQ_Gc?e=uLeaUz&isSPOFile=1&xsdata=MDV8MDJ8fDU0MzhlYTc0NmI3ZTRmNzk2MjBhMDhkZjU2NDk2NGQ0fGUyNGFjMDk0ZWZkODRhNmI5OGQ1YTEyOWIzMmE4YzlhfDB8MHw2MzkzMjQ1NDUzMzQxNDE0NTB8VW5rbm93bnxWR1ZoYlhOVFpXTjFjbWwwZVZObGNuWnBZMlY4ZXlKRFFTSTZJbFJsWVcxelgwRlVVRk5sY25acFkyVmZVMUJQVEU5R0lpd2lWaUk2SWpBdU1DNHdNREF3SWl3aVVDSTZJbGRwYmpNeUlpd2lRVTRpT2lKUGRHaGxjaUlzSWxkVUlqb3hNWDA9fDF8TDJOb1lYUnpMekU1T21FeFpUVXlNR1V6T1dJMVpqUTRORFk1T1dSaFlUSXdOREEzTmpjelptTXdRSFJvY21WaFpDNTJNaTl0WlhOellXZGxjeTh4TnprMk9EVTNOek15TnpVMHxjYzhiNGY5NTRhYTk0MWFkNjIwYTA4ZGY1NjQ5NjRkNHw1NTc0ZWQxYjlkMDQ0OWU3OGRkY2VkNzJlNTdkZmIyOQ%3D%3D&sdata=OXdRcFhxU0cvQ0JPNDdBeFVMK2c5bWovd012bjRNVG9RWjNXbnh6a25FND0%3D&ovuser=e24ac094-efd8-4a6b-98d5-a129b32a8c9a%2C2025ab05110%40wilp.bits-pilani.ac.in)

**Date of submission:** 10-Dec-2026

</div>

<div class="pagebreak"></div>

## Abstract

Patients often miss the start of a telehealth consultation because of device problems: a camera that is blocked by a permission setting, a microphone that is not selected, an outdated browser or a slow connection. We built a task-oriented conversational assistant that walks a patient or caregiver through a device-specific setup checklist, remembers which steps are already done across turns, troubleshoots problems using a (synthetic) sample troubleshooting guide with cited sources, raises a simulated support ticket when the guide does not help, and finally places the user in a simulated waiting room once all required steps and a pre-flight check pass. The system uses a modular pipeline: rule-assisted Naive Bayes intent classification, rule-based entity extraction, an explicit dialogue state with slot filling and corrections, BM25 retrieval over the guide, mock visit and device-check services, SQLite session persistence and three interfaces (REST API, web chat UI and CLI). On our Phase I evaluation, the system completes all five core scenarios (5 x 5 repeated runs, 100 % task success, 5.4 turns on average), passes all four negative/edge scenarios and 86 automated tests, reaches 0.848 intent accuracy (macro-F1 0.884) on 46 held-out utterances and Hit@1 = 1.0 on 16 retrieval queries, with median turn latency below 1 ms on a CPU. All data is synthetic; the assistant gives no medical advice.

## 1. Problem Definition

### 1.1 Problem statement

A telehealth visit can only start when the patient's device meets several conditions: a valid visit code, adequate bandwidth, a supported app or browser, camera and microphone permissions, a working audio/video test and an accepted consent form. Static FAQ pages do not know which of these the user has done, which device they use, or what failed. The goal is a conversational assistant that **tracks completed setup steps** and **uses a sample troubleshooting guide to help users join a simulated visit** (Appendix A, project 9).

### 1.2 Target users

- Patients (including less technical and older users) preparing for a scheduled video consultation.
- Caregivers setting up a device on behalf of a patient.
- Clinic front-desk staff who want to reduce "can't connect" calls (indirect beneficiaries).

### 1.3 Domain boundaries (in scope / out of scope)

| In scope | Out of scope (declined politely) |
|---|---|
| Visit-code validation against a synthetic schedule | Medical advice, symptoms, medication, diagnosis |
| Device-specific setup checklist (desktop browser, iOS app, Android app) | Booking, rescheduling, billing, insurance |
| Speed / browser / OS-version / permission checks (simulated) | Real video calls, real EHR or scheduling integration |
| Troubleshooting from a 16-entry sample guide with citations | Real patient data or credentials |
| Simulated escalation ticket and simulated waiting-room join | Emergency handling beyond an "call your local emergency number" message |

### 1.4 Measurable objectives

| ID | Objective | Target | Phase I result |
|---|---|---|---|
| O1 | Task success on the five core scenarios (scripted, repeated 5x) | >= 90 % | **100 %** (25/25) |
| O2 | Negative/edge scenarios handled without crash and with correct recovery | 100 % | **100 %** (4/4) |
| O3 | Intent accuracy on held-out utterances | >= 80 % | **84.8 %** (macro-F1 0.884) |
| O4 | Troubleshooting retrieval Hit@1 on labelled queries | >= 85 % | **100 %** (MRR 1.0) |
| O5 | Average turns to complete a core use case | <= 8 | **5.4** |
| O6 | Server-side turn latency (p95) | < 100 ms | **0.38 ms** |

## 2. Requirements and Use Cases

### 2.1 Functional requirements

| ID | Requirement |
|---|---|
| FR1 | Greet the user and explain capabilities; start a session with a unique ID. |
| FR2 | Collect the visit code; reject malformed codes (`TH-48`), unknown, cancelled and expired visits; accept a bare number (`4821`) when a code is expected. |
| FR3 | Collect the device type (desktop browser / iOS / Android) and show a device-specific checklist of 8 steps (7 required). |
| FR4 | Mark steps done from free text ("I installed the app and allowed the camera") and report progress / next step on request. |
| FR5 | Validate network speed (>= 1.5 Mbps), browser (Chrome/Edge 110+, Firefox 115+, Safari 16+) and OS version (iOS 15+, Android 10+). |
| FR6 | On a reported problem, retrieve the best troubleshooting entry for the user's device and component, cite it (`[TG-xx]`), ask whether it helped, try the next entry on "no", and escalate with a simulated ticket after 2 failed attempts or when nothing matches. |
| FR7 | Accept corrections of device and visit code at any point; reset only device-specific steps when the device changes. |
| FR8 | Block joining until required steps are done; run a pre-flight check; enforce the join window (15 min before to 30 min after start); return a simulated waiting-room link and queue position. |
| FR9 | Decline out-of-scope requests; give an emergency message for urgent medical phrases; keep the pending question so the task can resume. |
| FR10 | Handle empty, gibberish and over-long input; offer a menu after repeated misunderstanding; support "start over". |
| FR11 | Persist dialogue state and a turn log; expose the assistant over a REST API, a web UI and a CLI. |

### 2.2 Non-functional requirements

Reproducible (fixed seeds/clock in tests, pinned dependencies), runs on a laptop CPU without internet or API keys, no secrets in the repository, modular code with one module per member, safe error handling (no stack traces to users), synthetic data only.

### 2.3 Use cases (five distinct conversational scenarios)

| UC | Goal | Example user input | Required information | Expected behaviour / output | Validation / error case | Success criteria |
|---|---|---|---|---|---|---|
| UC1 - Start setup and collect missing information | Get a personalised checklist starting with no details | "Hi, I need to get ready for my video appointment" -> "TH-48" -> "4821" -> "I'll use my laptop with Chrome" | Visit code, device type | Asks for code, rejects `TH-48`, normalises `4821` to `TH-4821`, confirms visit, asks device, shows desktop checklist | Malformed / unknown code re-prompted | Visit TH-4821 validated, device = desktop, checklist shown, next step (internet check) requested |
| UC2 - Track completed steps across turns | Report progress in free text over several turns | "My visit code is TH-4821 and I'm on my laptop" -> "my speed test says 20 mbps" -> "I opened Chrome and allowed the camera and the mic" -> "what is left?" | Device, step mentions, speed value | Steps ticked each turn, progress "5/7 required done", next step = audio/video test | Speed read only while a speed is expected; low speed not ticked | 5/7 required steps ticked from free text; progress listed; correct next step |
| UC3 - Troubleshoot and escalate | Fix camera/microphone problems using the sample guide | "Code TH-4821, I have an Android phone" -> "my camera is not working" -> "yes that fixed it" -> "now the microphone is not detected" -> "no" | Device, component, outcome yes/no | Android-specific fix steps citing `[TG-03]`, camera ticked on "yes"; `[TG-06]` for mic; ticket `SUP-XXXXXX` after failed attempts | No matching guide entry or 2 failed attempts -> escalation | TG-03 cited and camera ticked; TG-06 cited; SUP- ticket created after "no" |
| UC4 - Correct device and visit code | Correct earlier information mid-dialogue | "TH-4821 on Android" -> "speed is 30 mbps" -> "I installed the app and allowed the camera" -> "Actually I'm on an iPhone, not Android" -> "sorry, my code is actually TH-7742" | New device / new code | Device-specific steps reset, generic steps kept, new code re-validated, correction logged | Negated device ("iPhone, not Android") resolved correctly | Device android -> ios (app/camera reset, network kept); code TH-4821 -> TH-7742; 2 corrections logged |
| UC5 - Join the simulated visit | Enter the waiting room when ready | "TH-4821, laptop, using Chrome" -> "join my visit" -> "speed test 15 mbps" -> "the audio and video test worked" -> "I accepted the consent form" -> "yes" (join) | All required steps, visit in join window | First join blocked with open steps listed; after completion pre-flight passes and a simulated waiting-room URL + queue position are returned | Join blocked outside the window ("too early") or when a check fails | First join blocked; final outcome = `waiting_room` with simulated link |

Negative/edge scenarios: **EC1** empty and gibberish input, **EC2** cancelled / unknown / expired visit codes, **EC3** unsupported browser and low bandwidth, **EC4** out-of-scope and urgent medical input.

## 3. System Architecture and Data Flow

### 3.1 High-level architecture

![Architecture](diagrams/architecture.png)

The system is a layered, modular pipeline; each box in Figure 1 is a Python module, and its colour shows which member owns it.

- **Interfaces (3 front ends, 1 service).** The web chat UI talks to the FastAPI REST API; the CLI and the Streamlit app call `AssistantService` directly. All three therefore share one code path: `AssistantService.chat()` loads the session's `DialogueState` from SQLite, calls `DialogueManager.handle()`, then saves the new state and logs both turns.
- **Dialogue management (the core).** `DialogueManager.handle()` first runs an **urgent-phrase safety gate**, then calls the NLU, re-reads the intent in context using `state.pending`, fills and validates slots, and runs the rule-based policy. The policy consults the checklist and the BM25 retriever, and calls the mock visit and pre-flight services. Replies are rendered from templates, so every instruction comes from curated data.
- **Optional LLM layer (Streamlit only).** In the Streamlit app's default mode, `GeminiEnhancer` rewrites the grounded template reply into friendlier wording, given the dialogue state as context. It never changes the state, is skipped for urgent turns, and falls back to the template reply when no API key is set or the call fails. The REST API, web UI and CLI are fully deterministic and work offline.
- **Data.** All knowledge is synthetic JSON in `data/` (intents, setup steps, troubleshooting guide, visits); runtime state lives in SQLite (`sessions`, `turns`).

<div style="break-inside: avoid; page-break-inside: avoid" markdown="1">

### 3.2 User-to-response pipeline

![Pipeline](diagrams/pipeline.png)

</div>

**One turn traced through the pipeline.** The table follows a real turn (fresh session, `pending = visit_code`) through each stage; the values are the actual outputs of the code.

| Stage (Figure 2) | Data at this stage |
|---|---|
| 1. User message | `"TH-4821, I'm on my laptop with Chrome"` |
| 3. Preprocess | `"th-4821, i am on my laptop with chrome"`, tokens `[th-4821, i, am, on, my, laptop, with, chrome]` |
| 4. NLU | Naive Bayes intent `correction` (0.99); entities `{visit_code: TH-4821, device_type: desktop, browser: chrome}` |
| 5. Safety gate | no urgent phrase, continue |
| 6. Contextualise | not a correction of earlier values (nothing was set yet) and it carries new entities, so it is re-labelled `provide_info`; `TurnResult.nlu_intent` keeps `correction` for debugging |
| 7. Slot filling and validation | `VisitService.lookup("TH-4821")` returns a joinable visit, so step `visit_code` is done; device set to desktop; Chrome passes the compatibility check, so step `app` is done |
| 8. Policy | next required step is `network`, so `pending = speed` |
| 9. Response | visit details, device confirmation, checklist (2/7 required done) and the speed-test instruction; actions `[visit_validated]` |
| 11. Save | state JSON written to `sessions`; user and assistant turns appended to `turns` |

This example also shows why stage 6 exists: the classifier alone would have treated the user's first message as a correction.

<div style="break-inside: avoid; page-break-inside: avoid" markdown="1">

### 3.3 Dialogue state machine

![State machine](diagrams/states.png)

</div>

### 3.4 Error handling and safety

| Situation | Where it is handled | Behaviour |
|---|---|---|
| Message over 2,000 characters | `interface/api.py` (Pydantic `max_length`) | HTTP 422; nothing reaches the dialogue manager |
| Unknown session id | `interface/api.py` | HTTP 404 with a hint to call `POST /sessions` |
| Unexpected exception | `interface/api.py` exception handler | HTTP 500 with a safe generic message; details only in the server log |
| Empty input / input over 500 characters | `nlu/preprocess.py`, `DialogueManager.handle()` | Empty: the pending question is asked again. Long: truncated, and the user is told |
| Urgent medical phrase | `DialogueManager.handle()` safety gate (`URGENT_RE`) | Emergency message on every turn, before intent handling; setup state untouched; Gemini rewriting bypassed |
| Out-of-scope request (dose, diagnosis, billing) | Intent `out_of_scope` | Polite refusal, then the pending question is repeated |
| Invalid / unknown / cancelled / expired visit code | `VisitService.lookup()` + `_set_visit_code()` | Specific reason; same question kept; after 3 failures the user is pointed to guide entry TG-12 |
| Unrecognised input | `_on_unknown()` | Re-prompt; after 2 in a row, a menu of example commands |
| Gemini timeout, HTTP error or missing key | `GeminiEnhancer.enhance()` | Falls back to the deterministic template reply; the reason is shown in the debug panel |

### 3.5 Component responsibilities and data stores

| Component | File(s) | Responsibility |
|---|---|---|
| Preprocessor | `nlu/preprocess.py` | Unicode normalisation, lower-casing, contraction expansion, tokenisation, light stemming, synonym canonicalisation (e.g. *webcam -> camera*, *mic -> microphone*), 500-char truncation |
| Intent classifier | `nlu/intent_classifier.py` | High-precision regex rules (corrections, yes/no, greetings, out-of-scope/urgent) then multinomial Naive Bayes (unigrams + bigrams + negation flag, Laplace alpha = 0.5); `unknown` below 0.40 confidence |
| Entity extractor | `nlu/entities.py` | Visit code (`TH-1234`, `th 1234`, bare digits when expected), invalid codes, device + negated device, browser + version, OS version, speed in Mbps, step mentions |
| Dialogue state | `dialogue/state.py` | Slots, completed steps, pending question, active issue + tried guide IDs, corrections, escalations, counters, outcome, recent history; JSON-serialisable |
| Dialogue manager | `dialogue/manager.py` | Urgent-phrase safety gate, contextualisation, slot filling, validation, correction handling, intent policy, escalation, join gating |
| Response templates | `dialogue/responses.py` | Deterministic NLG (checklists, next-step instructions, fix steps with citation) |
| Checklist | `knowledge/checklist.py` + `data/setup_steps.json` | 8 steps with device-specific instructions, progress and next-step selection |
| Retriever | `knowledge/retriever.py` + `data/troubleshooting_guide.json` | BM25 (k1 = 1.5, b = 0.75) with title/keyword field boosting, device filter and +2.0 step boost |
| Visit service | `services/visit_service.py` + `data/visits.json` | Synthetic schedule (relative times), status/join-window checks, simulated waiting-room link |
| Pre-flight check | `services/device_check.py` | Browser/OS compatibility, speed threshold, camera/mic state |
| LLM enhancer (optional) | `services/llm_enhancer.py` | Streamlit only: rewrites the grounded reply with Gemini (`gemini-2.5-flash`, temperature 0.3, 12 s timeout); safety bypass and deterministic fallback |
| Session store | `storage/session_store.py` | SQLite tables `sessions(session_id, state_json, updated_at)` and `turns(id, session_id, role, text, intent, confidence, created_at)` |
| Interfaces | `interface/service.py`, `api.py`, `cli.py`, `static/index.html`, `streamlit_app.py` | `AssistantService` (shared load-handle-save path), FastAPI REST, browser chat with live checklist sidebar, Streamlit chat app, terminal chat |

### 3.6 Module interfaces

| Module (owner) | Public interface | Input -> output |
|---|---|---|
| NLU (Balaji) | `preprocess(text, max_chars=500)`; `HybridIntentClassifier.predict(text)`; `EntityExtractor.extract(text, expected_slot)` | raw text -> `Preprocessed` tokens; `IntentPrediction(intent, confidence, source)`; `Entities` (visit code, device, browser, versions, speed, steps) |
| Dialogue (Suresh) | `DialogueManager.handle(state, text)`; `DialogueManager.summary(state)`; `DialogueState.to_dict()/from_dict()` | current state + user text -> `TurnResult(reply, intent, confidence, entities, actions, nlu_intent)` and the updated state (`intent` is what the policy acted on; `nlu_intent` is the raw classifier output) |
| Knowledge (Mohitha) | `SetupChecklist.steps_for(device)`, `.next_step(device, completed)`, `.progress(device, completed)`; `GuideRetriever.search(query, device, top_k, exclude, prefer_steps)` | device + completed steps -> next `Step` / progress; query -> ranked `RetrievalHit(entry, score)` |
| Services & storage (Ramesh) | `VisitService.lookup(code)`, `.join(code, session_id)`; `run_preflight(...)`; `SessionStore.load/save/log_turn/transcript` | code -> `VisitLookup` / `JoinResult`; device facts -> `CheckResult` list; session ID <-> JSON state in SQLite |
| LLM enhancer (Ramesh) | `GeminiEnhancer.enhance(user_message, result, summary, history)` | `TurnResult` + state summary -> `EnhancementResult(reply, engine, model, fallback_reason)`; `engine` is `llm` or `rule_based` |
| Interfaces (Ramesh) | `AssistantService.start_session()`, `.chat(session_id, message)`; REST `POST /sessions`, `POST /chat`, `GET /sessions/{id}`, `GET /sessions/{id}/transcript`; CLI; Streamlit app (`streamlit run streamlit_app.py`) | HTTP / terminal text -> JSON reply with intent, confidence and state summary |

## 4. Technology Decisions and Justification

| Decision | Alternatives considered | Why we chose it (Phase I) |
|---|---|---|
| **Hybrid rules + Naive Bayes** for intents (implemented from scratch) | Fine-tuned BERT/DistilBERT, LLM prompting, Rasa DIET | Small synthetic dataset (178 utterances, 15 intents); NB trains in milliseconds, is fully explainable and reproducible without GPU or API keys. Rules give near-perfect precision for short turns ("no", "actually ... not ...") where bag-of-words is weak. A transformer encoder is planned for Phase II. |
| **Rule-based entity extraction** | CRF / spaCy NER | Entities are highly structured (codes, versions, speeds) and enumerable (devices, browsers); regex + gazetteers are precise and testable. |
| **Explicit frame-based dialogue state + hand-written policy** | End-to-end neural/LLM dialogue | The task has hard constraints (cannot join before steps are done, join window, escalation rule) that must be guaranteed and auditable in a healthcare-adjacent setting. |
| **BM25 retrieval with citations** | Dense embeddings, LLM RAG | Guide is small and keyword-rich; BM25 is deterministic, needs no model download, and lets us cite the exact entry. Dense/hybrid retrieval is a Phase II comparison. |
| **Template NLG** | LLM generation | No hallucination risk; every instruction comes from the curated guide or checklist. |
| **Optional Gemini rewrite, Streamlit only** (`gemini-2.5-flash` over REST with `httpx`) | Always-on LLM generation, local LLM | Friendlier wording for the public demo while keeping the deterministic core as the source of truth: the LLM sees only the grounded reply and state summary, cannot change the state, is bypassed for urgent turns and falls back on any error. Keeps the core runnable offline and testable. |
| **Urgent-phrase check before the classifier** | Rely on the `out_of_scope` intent | Safety must not depend on a statistical classifier that can be wrong; a keyword gate is cheap, deterministic and deliberately over-triggers. |
| **FastAPI + static HTML/JS UI + Streamlit UI + CLI** | Flask, Gradio | FastAPI gives typed request validation (e.g. 422 for > 2000-char payloads) and auto Swagger docs; a dependency-free static UI keeps the install small; Streamlit gives a free public deployment (Streamlit Community Cloud) for the demo; the CLI with `--debug` shows NLU and state per turn. All four share `AssistantService`, so behaviour is identical. |
| **SQLite persistence** | Redis, in-memory dict | Zero-configuration, file-based, survives restarts, enables transcripts for evaluation. |
| **Mock services with relative time** | Real scheduling API | Required by the brief (no real external actions); relative offsets keep the demo working at any time; tests inject a fixed clock. |

## 5. Dialogue-State Design

```text
DialogueState                      (dialogue/state.py; saved as JSON in SQLite after every turn)
  session_id, turn
  slots:            visit_code, device_type, browser, browser_version, os_version, speed_mbps
  visit:            {code, provider, department, start, status}       # result of the visit lookup
  completed_steps:  ordered list of step ids  (visit_code, network, app, camera, microphone,
                                               av_test, consent, location[optional])
  pending:          question the assistant is waiting on
                    (visit_code | device_type | speed | resolution | confirm_join | None)
  last_suggested_step, checklist_shown
  issue:            {query, prefer:[step ids], tried:[TG ids], related_step, mark_on_fix}
  corrections:      [{turn, slot, old, new}]
  escalations:      [{ticket, issue, tried, device, visit_code}]
  invalid_code_attempts, unknown_streak
  outcome:          None | {status: waiting_room | ready_too_early, waiting_room_url, queue_position, visit_code}
  history:          last 20 {role, text, intent} entries
```

**Safety first.** Before any of the steps below, every message is checked for urgent phrases (*chest pain, bleeding, cannot breathe, heart attack, ...*). A match produces the emergency message, leaves the setup state untouched and repeats the pending question, whatever intent the classifier predicted.

**How context is carried.** (1) The `pending` field tells the NLU what is expected, so short replies are interpreted in context: `4821` becomes a visit code when `pending = visit_code`, `20` becomes a speed when `pending = speed`, and "yes/no" are routed to the troubleshooting outcome when `pending = resolution` or to joining when `pending = confirm_join`. (2) Low-confidence intents that carry entities are re-labelled `provide_info`. (3) "My camera is not working" before a device is known is stored as the active issue; once the device arrives, the retriever answers it for that device (test `test_context_carried_for_issue_without_device`).

**Corrections.** A correction rule (*actually / sorry / I meant / not X*) plus the negated-device tracker identifies the new value. Changing the device removes only device-specific steps (`app`, `camera`, `microphone`, `av_test`) and keeps generic progress (`visit_code`, `network`, `consent`); changing the code re-runs the lookup. Each change is appended to `corrections`.

**Missing and invalid information.** The policy always asks for the first missing prerequisite (visit code -> device -> next step). Validation failures produce a specific reason and keep the same pending question; after 3 invalid codes the assistant points to guide entry TG-12. Below 1.5 Mbps the network step stays open and the network guide (TG-09) is offered; after a "yes" the user must re-run the speed test.

## 6. Implementation

- **Language/runtime:** Python 3.10.12; no ML libraries (classifier and BM25 implemented in ~250 lines).
- **Libraries:** FastAPI 0.119.1, Starlette 0.48.0, Streamlit 1.65.0, Pydantic 2.x, Uvicorn 0.x, pytest 8.3.4, httpx 0.28.1 (versions pinned in `requirements.txt`).
- **Model identifiers:** `NaiveBayesIntentClassifier(alpha=0.5)` trained on `data/intents.json` at start-up; `GuideRetriever(k1=1.5, b=0.75, min_score=1.0, step_boost=2.0)` over `data/troubleshooting_guide.json` (16 entries). The Streamlit front-end also supports an optional **LLM-enhanced (Gemini)** default mode (`gemini-2.5-flash` via `GeminiEnhancer`, grounded in the deterministic dialogue state and guide citations) with **Rule-based (offline)** as the secondary option and automatic fallback when `GEMINI_API_KEY` is unset.
- **Size:** ~2,300 lines of Python across 7 sub-packages, 6 synthetic JSON data files, 86 tests.
- **Run:** `python -m uvicorn telehealth_assistant.interface.api:app` (web UI at `http://127.0.0.1:8000`, Swagger at `/docs`) or `python -m telehealth_assistant --debug` (CLI).
- **Safety:** inputs truncated to 500 characters (API rejects > 2,000 with 422), generic error handler returns a safe message, no secrets (`.env.example` only), all names, visits and URLs are fictional (`telehealth.example.invalid`).

### 6.1 Screenshots

![Web UI - start](screenshots/01_web_ui_start.png)
*Figure 4. Web UI at session start.*

![UC1](screenshots/02_uc1_missing_info.png)
*Figure 5. UC1 - invalid code rejected, bare number accepted, device collected.*

![UC3](screenshots/03_uc3_troubleshooting_citation.png)
*Figure 6. UC3 - device-specific troubleshooting with guide citation [TG-03]; the sidebar shows tracked progress.*

![UC4](screenshots/04_uc4_correction.png)
*Figure 7. UC4 - device correction resets device-specific steps and keeps generic progress.*

![UC5 blocked](screenshots/05_uc5_join_blocked.png)
*Figure 8. UC5 - join blocked until the consent step is done.*

![UC5 waiting room](screenshots/06_uc5_waiting_room.png)
*Figure 9. UC5 - pre-flight passed, simulated waiting room joined (actionable outcome).*

![API docs](screenshots/07_api_docs.png)
*Figure 10. REST API (Swagger UI).*

![CLI](screenshots/08_cli_demo.png)
*Figure 11. CLI with `--debug` showing intent, entities and state per turn.*

![Prayogshala 1](../Videos/Prayogshala_1.png)
*Figure 11c. CLI run on the Prayogshala remote lab (JupyterLab terminal, `python -m telehealth_assistant --debug`): visit code TH-4821 validated, laptop and Chrome detected, setup checklist shown and internet check passed.*

![Prayogshala 2](../Videos/Prayogshala_2.png)
*Figure 11d. CLI run on the Prayogshala remote lab (continued): camera, microphone, audio/video test and consent steps marked done (7/7 required), pre-flight check passed and simulated waiting room joined.*

![Streamlit](screenshots/11_streamlit_ui.png)
*Figure 11b. Streamlit UI (`streamlit run streamlit_app.py`, deployed at https://conv-ai-assign1-grp9.streamlit.app/) calling the same `AssistantService`: checklist sidebar and troubleshooting with citation.*

## 7. Conversation Transcripts

The transcripts below are generated by `python scripts/run_scenarios.py` against the real dialogue manager with a fixed simulated clock (2026-12-02 10:00). The grey line under each user turn shows the NLU output and system actions.

<div class="transcript" markdown="1">

### UC1 - Start setup and collect missing / invalid information

**Goal:** User starts without details; assistant asks for the visit code, rejects an invalid one, validates a correct one, asks for the device and returns a device-specific checklist.

**Success criteria:** Visit TH-4821 validated, device = desktop, checklist shown, next step (internet check) requested.

**Simulated clock:** 2026-12-02 10:00

---

**Assistant:**  
Hi! I'm the Telehealth Setup Assistant. I'll help you get your device ready and join your (simulated) video visit. I can track your setup steps, troubleshoot camera, microphone, sound, connection or app problems, and connect you to the waiting room when you're ready.  
  
What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** Hi, I need to get ready for my video appointment  
<sub>intent=`start_setup` conf=1.0</sub>

**Assistant:**  
Sure, let's get you ready for your video visit.  
  
What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** TH-48  
<sub>intent=`provide_info` conf=0.0 entities=`{'invalid_visit_code': 'TH-48'}` actions=`['reject_invalid_code']`</sub>

**Assistant:**  
'TH-48' doesn't look like a visit code. Codes are TH followed by 4 digits, e.g. TH-1234.

**User:** 4821  
<sub>intent=`provide_info` conf=0.0 entities=`{'visit_code': 'TH-4821'}` actions=`['visit_validated']`</sub>

**Assistant:**  
Found your visit TH-4821: General Medicine with Dr. Asha Rao (synthetic) at 2026-12-02 10:10.  
  
Which device will you use for the visit? Reply with one of: laptop/desktop (browser), iPhone/iPad, or Android phone/tablet.

**User:** I'll use my laptop with Chrome  
<sub>intent=`provide_info` conf=0.89 entities=`{'device_type': 'desktop', 'browser': 'chrome'}`</sub>

**Assistant:**  
Great - device set to: Laptop / desktop (web browser).  
  
Chrome is a supported browser - marked 'open a supported browser' as done.  
  
Setup checklist for Laptop / desktop (web browser) (2/7 required done):  
[x] Confirm your visit code  
[ ] Check your internet connection  
[x] Install the app or open a supported browser  
[ ] Allow camera access  
[ ] Allow microphone access  
[ ] Run the audio/video test  
[ ] Accept the telehealth consent form  
[ ] Find a quiet, private, well-lit place (optional)  
  
Next step (2/7 required done): Check your internet connection.  
Run a speed test (for example in your browser) and tell me the result. You need at least 1.5 Mbps upload and download. Wi-Fi close to the router or a wired connection works best.

---

**Result:** PASS  
Final completed steps: ['visit_code', 'app']  
Outcome: None  
Corrections: []  
Escalations: []


</div>

<div class="transcript" markdown="1">

### UC2 - Track completed setup steps across turns

**Goal:** User reports several completed steps in free text over multiple turns; assistant ticks them, reports progress and gives the next pending step.

**Success criteria:** 5/7 required steps ticked from free text; progress listed; next step = audio/video test.

**Simulated clock:** 2026-12-02 10:00

---

**Assistant:**  
Hi! I'm the Telehealth Setup Assistant. I'll help you get your device ready and join your (simulated) video visit. I can track your setup steps, troubleshoot camera, microphone, sound, connection or app problems, and connect you to the waiting room when you're ready.  
  
What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** My visit code is TH-4821 and I'm on my laptop  
<sub>intent=`provide_info` conf=0.999 entities=`{'visit_code': 'TH-4821', 'device_type': 'desktop'}` actions=`['visit_validated']`</sub>

**Assistant:**  
Found your visit TH-4821: General Medicine with Dr. Asha Rao (synthetic) at 2026-12-02 10:10.  
  
Great - device set to: Laptop / desktop (web browser).  
  
Setup checklist for Laptop / desktop (web browser) (1/7 required done):  
[x] Confirm your visit code  
[ ] Check your internet connection  
[ ] Install the app or open a supported browser  
[ ] Allow camera access  
[ ] Allow microphone access  
[ ] Run the audio/video test  
[ ] Accept the telehealth consent form  
[ ] Find a quiet, private, well-lit place (optional)  
  
Next step (1/7 required done): Check your internet connection.  
Run a speed test (for example in your browser) and tell me the result. You need at least 1.5 Mbps upload and download. Wi-Fi close to the router or a wired connection works best.

**User:** my speed test says 20 mbps  
<sub>intent=`report_problem` conf=0.709 entities=`{'speed_mbps': 20.0, 'steps': ['network']}` actions=`['network_ok']`</sub>

**Assistant:**  
20 Mbps meets the 1.5 Mbps minimum - internet check done.  
  
Next step (2/7 required done): Install the app or open a supported browser.  
Use a supported browser: Chrome 110+, Edge 110+, Firefox 115+ or Safari 16+. Internet Explorer is not supported. No installation is needed.

**User:** I opened Chrome and allowed the camera and the mic  
<sub>intent=`report_step_done` conf=1.0 entities=`{'device_type': 'desktop', 'browser': 'chrome', 'steps': ['app', 'camera', 'microphone']}` actions=`['steps_marked']`</sub>

**Assistant:**  
Chrome is a supported browser - marked 'open a supported browser' as done.  
  
Marked as done: Allow camera access and Allow microphone access.  
  
Next step (5/7 required done): Run the audio/video test.  
Open the 'Test my device' page from the visit link. You should see yourself and the sound bar should move when you speak.

**User:** what is left?  
<sub>intent=`ask_progress` conf=0.918</sub>

**Assistant:**  
Setup checklist for Laptop / desktop (web browser) (5/7 required done):  
[x] Confirm your visit code  
[x] Check your internet connection  
[x] Install the app or open a supported browser  
[x] Allow camera access  
[x] Allow microphone access  
[ ] Run the audio/video test  
[ ] Accept the telehealth consent form  
[ ] Find a quiet, private, well-lit place (optional)  
  
Next: Run the audio/video test. Say 'next step' for instructions.

**User:** next step  
<sub>intent=`ask_next_step` conf=0.967</sub>

**Assistant:**  
Next step (5/7 required done): Run the audio/video test.  
Open the 'Test my device' page from the visit link. You should see yourself and the sound bar should move when you speak.

---

**Result:** PASS  
Final completed steps: ['visit_code', 'network', 'app', 'camera', 'microphone']  
Outcome: None  
Corrections: []  
Escalations: []


</div>

<div class="transcript" markdown="1">

### UC3 - Troubleshoot a problem with the sample guide (cited) and escalate if unresolved

**Goal:** Android user reports a camera problem; assistant retrieves the matching guide entry and cites it. Later a microphone problem is not fixed by the guide, so a mock support ticket is raised.

**Success criteria:** TG-03 cited and camera ticked after 'yes'; TG-06 cited for mic; after 'no' a SUP- ticket is created.

**Simulated clock:** 2026-12-02 10:00

---

**Assistant:**  
Hi! I'm the Telehealth Setup Assistant. I'll help you get your device ready and join your (simulated) video visit. I can track your setup steps, troubleshoot camera, microphone, sound, connection or app problems, and connect you to the waiting room when you're ready.  
  
What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** Code TH-4821, I have an Android phone  
<sub>intent=`provide_info` conf=0.802 entities=`{'visit_code': 'TH-4821', 'device_type': 'android'}` actions=`['visit_validated']`</sub>

**Assistant:**  
Found your visit TH-4821: General Medicine with Dr. Asha Rao (synthetic) at 2026-12-02 10:10.  
  
Great - device set to: Android phone / tablet (Android app).  
  
Setup checklist for Android phone / tablet (Android app) (1/7 required done):  
[x] Confirm your visit code  
[ ] Check your internet connection  
[ ] Install the app or open a supported browser  
[ ] Allow camera access  
[ ] Allow microphone access  
[ ] Run the audio/video test  
[ ] Accept the telehealth consent form  
[ ] Find a quiet, private, well-lit place (optional)  
  
Next step (1/7 required done): Check your internet connection.  
Run a speed test (for example in your browser) and tell me the result. You need at least 1.5 Mbps upload and download. Wi-Fi close to the router or a wired connection works best.

**User:** my camera is not working  
<sub>intent=`report_problem` conf=1.0 entities=`{'steps': ['camera']}` actions=`['retrieved_TG-03']`</sub>

**Assistant:**  
Let's try this - Camera permission denied on Android:  
1. Open Settings > Apps > CareConnect > Permissions > Camera and allow it.  
2. Close other camera apps.  
3. Restart the CareConnect app.  
Source: Troubleshooting Guide [TG-03] "Camera permission denied on Android".  
Did that fix it? (yes/no)

**User:** yes that fixed it  
<sub>intent=`affirm` conf=0.991 actions=`['issue_resolved']`</sub>

**Assistant:**  
Great, glad that fixed it! Marked 'Allow camera access' as done.  
  
Next step (2/7 required done): Check your internet connection.  
Run a speed test (for example in your browser) and tell me the result. You need at least 1.5 Mbps upload and download. Wi-Fi close to the router or a wired connection works best.

**User:** now the microphone is not detected  
<sub>intent=`report_problem` conf=1.0 entities=`{'steps': ['microphone']}` actions=`['retrieved_TG-06']`</sub>

**Assistant:**  
Let's try this - Microphone not working on Android:  
1. Open Settings > Apps > CareConnect > Permissions > Microphone and allow it.  
2. Disconnect Bluetooth devices you are not using.  
3. Restart the app.  
Source: Troubleshooting Guide [TG-06] "Microphone not working on Android".  
Did that fix it? (yes/no)

**User:** no  
<sub>intent=`deny` conf=1.0 actions=`['escalated']`</sub>

**Assistant:**  
Sorry, the guide steps didn't solve it. I've flagged this for the (simulated) support team - ticket SUP-7D3AB9. They will contact you before the visit. You can keep going with the other setup steps meanwhile.  
  
Next step (2/7 required done): Check your internet connection.  
Run a speed test (for example in your browser) and tell me the result. You need at least 1.5 Mbps upload and download. Wi-Fi close to the router or a wired connection works best.

**User:** what is left?  
<sub>intent=`ask_progress` conf=0.918</sub>

**Assistant:**  
Setup checklist for Android phone / tablet (Android app) (2/7 required done):  
[x] Confirm your visit code  
[ ] Check your internet connection  
[ ] Install the app or open a supported browser  
[x] Allow camera access  
[ ] Allow microphone access  
[ ] Run the audio/video test  
[ ] Accept the telehealth consent form  
[ ] Find a quiet, private, well-lit place (optional)  
  
Next: Check your internet connection. Say 'next step' for instructions.

---

**Result:** PASS  
Final completed steps: ['visit_code', 'camera']  
Outcome: None  
Corrections: []  
Escalations: [{'ticket': 'SUP-7D3AB9', 'issue': 'now the microphone is not detected', 'tried': ['TG-06'], 'device': 'android', 'visit_code': 'TH-4821'}]


</div>

<div class="transcript" markdown="1">

### UC4 - Apply user corrections (device and visit code)

**Goal:** User corrects the device after finishing device-specific steps and then corrects the visit code; assistant updates state, resets only the device-specific steps and re-validates the new code.

**Success criteria:** Device android->ios (app/camera reset, network kept); code TH-4821->TH-7742 re-validated; 2 corrections logged.

**Simulated clock:** 2026-12-02 10:00

---

**Assistant:**  
Hi! I'm the Telehealth Setup Assistant. I'll help you get your device ready and join your (simulated) video visit. I can track your setup steps, troubleshoot camera, microphone, sound, connection or app problems, and connect you to the waiting room when you're ready.  
  
What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** TH-4821 on Android  
<sub>intent=`provide_info` conf=0.393 entities=`{'visit_code': 'TH-4821', 'device_type': 'android'}` actions=`['visit_validated']`</sub>

**Assistant:**  
Found your visit TH-4821: General Medicine with Dr. Asha Rao (synthetic) at 2026-12-02 10:10.  
  
Great - device set to: Android phone / tablet (Android app).  
  
Setup checklist for Android phone / tablet (Android app) (1/7 required done):  
[x] Confirm your visit code  
[ ] Check your internet connection  
[ ] Install the app or open a supported browser  
[ ] Allow camera access  
[ ] Allow microphone access  
[ ] Run the audio/video test  
[ ] Accept the telehealth consent form  
[ ] Find a quiet, private, well-lit place (optional)  
  
Next step (1/7 required done): Check your internet connection.  
Run a speed test (for example in your browser) and tell me the result. You need at least 1.5 Mbps upload and download. Wi-Fi close to the router or a wired connection works best.

**User:** speed is 30 mbps  
<sub>intent=`report_problem` conf=0.501 entities=`{'speed_mbps': 30.0, 'steps': ['network']}` actions=`['network_ok']`</sub>

**Assistant:**  
30 Mbps meets the 1.5 Mbps minimum - internet check done.  
  
Next step (2/7 required done): Install the app or open a supported browser.  
Install 'CareConnect Telehealth' from Google Play (requires Android 10 or later) and sign in with the visit code.

**User:** I installed the app and allowed the camera  
<sub>intent=`report_step_done` conf=0.999 entities=`{'steps': ['app', 'camera']}` actions=`['steps_marked']`</sub>

**Assistant:**  
Marked as done: Install the app or open a supported browser and Allow camera access.  
  
Next step (4/7 required done): Allow microphone access.  
Open Settings > Apps > CareConnect > Permissions > Microphone and choose 'Allow only while using the app'.

**User:** Actually I'm on an iPhone, not Android  
<sub>intent=`correction` conf=1.0 entities=`{'device_type': 'ios', 'negated_device_types': ['android']}` actions=`['correct_device_type']`</sub>

**Assistant:**  
Got it - switched your device from Android phone / tablet (Android app) to iPhone / iPad (iOS app). I've reset install the app or open a supported browser and allow camera access because they have to be done again on the new device; your other progress is kept.  
  
Next step (2/7 required done): Install the app or open a supported browser.  
Install 'CareConnect Telehealth' from the App Store (requires iOS 15 or later) and sign in with the visit code.

**User:** sorry, my code is actually TH-7742  
<sub>intent=`correction` conf=1.0 entities=`{'visit_code': 'TH-7742'}` actions=`['correct_visit_code', 'visit_validated']`</sub>

**Assistant:**  
Updated your visit code from TH-4821 to TH-7742. Found your visit TH-7742: Physiotherapy with Mr. Leo Tan (synthetic) at 2026-12-02 10:05.  
  
Next step (2/7 required done): Install the app or open a supported browser.  
Install 'CareConnect Telehealth' from the App Store (requires iOS 15 or later) and sign in with the visit code.

**User:** what is left?  
<sub>intent=`ask_progress` conf=0.918</sub>

**Assistant:**  
Setup checklist for iPhone / iPad (iOS app) (2/7 required done):  
[x] Confirm your visit code  
[x] Check your internet connection  
[ ] Install the app or open a supported browser  
[ ] Allow camera access  
[ ] Allow microphone access  
[ ] Run the audio/video test  
[ ] Accept the telehealth consent form  
[ ] Find a quiet, private, well-lit place (optional)  
  
Next: Install the app or open a supported browser. Say 'next step' for instructions.

---

**Result:** PASS  
Final completed steps: ['visit_code', 'network']  
Outcome: None  
Corrections: [{'turn': 4, 'slot': 'device_type', 'old': 'android', 'new': 'ios'}, {'turn': 5, 'slot': 'visit_code', 'old': 'TH-4821', 'new': 'TH-7742'}]  
Escalations: []


</div>

<div class="transcript" markdown="1">

### UC5 - Join the simulated visit (blocked until ready, then waiting room)

**Goal:** User tries to join too early in the checklist and is blocked with the missing steps; after completing them, pre-flight checks pass and the user is placed in the simulated waiting room.

**Success criteria:** First join blocked (missing steps listed); after completion, outcome = waiting_room with simulated link.

**Simulated clock:** 2026-12-02 10:00

---

**Assistant:**  
Hi! I'm the Telehealth Setup Assistant. I'll help you get your device ready and join your (simulated) video visit. I can track your setup steps, troubleshoot camera, microphone, sound, connection or app problems, and connect you to the waiting room when you're ready.  
  
What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** TH-4821, laptop, using Chrome  
<sub>intent=`provide_info` conf=0.674 entities=`{'visit_code': 'TH-4821', 'device_type': 'desktop', 'browser': 'chrome'}` actions=`['visit_validated']`</sub>

**Assistant:**  
Found your visit TH-4821: General Medicine with Dr. Asha Rao (synthetic) at 2026-12-02 10:10.  
  
Great - device set to: Laptop / desktop (web browser).  
  
Chrome is a supported browser - marked 'open a supported browser' as done.  
  
Setup checklist for Laptop / desktop (web browser) (2/7 required done):  
[x] Confirm your visit code  
[ ] Check your internet connection  
[x] Install the app or open a supported browser  
[ ] Allow camera access  
[ ] Allow microphone access  
[ ] Run the audio/video test  
[ ] Accept the telehealth consent form  
[ ] Find a quiet, private, well-lit place (optional)  
  
Next step (2/7 required done): Check your internet connection.  
Run a speed test (for example in your browser) and tell me the result. You need at least 1.5 Mbps upload and download. Wi-Fi close to the router or a wired connection works best.

**User:** join my visit  
<sub>intent=`join_visit` conf=0.977 actions=`['join_blocked']`</sub>

**Assistant:**  
You can't join yet - these required steps are still open: check your internet connection, allow camera access, allow microphone access, run the audio/video test and accept the telehealth consent form.  
  
Next step (2/7 required done): Check your internet connection.  
Run a speed test (for example in your browser) and tell me the result. You need at least 1.5 Mbps upload and download. Wi-Fi close to the router or a wired connection works best.

**User:** speed test 15 mbps  
<sub>intent=`report_step_done` conf=0.693 entities=`{'speed_mbps': 15.0, 'steps': ['network']}` actions=`['network_ok']`</sub>

**Assistant:**  
15 Mbps meets the 1.5 Mbps minimum - internet check done.  
  
Next step (3/7 required done): Allow camera access.  
When the browser asks, click 'Allow' for the camera. If you blocked it earlier, click the camera icon in the address bar and choose 'Always allow'.

**User:** the audio and video test worked  
<sub>intent=`report_step_done` conf=0.999 entities=`{'steps': ['av_test']}` actions=`['steps_marked']`</sub>

**Assistant:**  
Marked as done: Run the audio/video test, Allow camera access and Allow microphone access. (A working audio/video test also confirms camera and microphone access.)  
  
Next step (6/7 required done): Accept the telehealth consent form.  
Read the (sample) telehealth consent form shown before the visit and tick 'I agree'. This is a simulated form; no real data is collected.

**User:** I accepted the consent form  
<sub>intent=`report_step_done` conf=0.997 entities=`{'steps': ['consent']}` actions=`['steps_marked']`</sub>

**Assistant:**  
Marked as done: Accept the telehealth consent form.  
  
All 7 required steps are done - you're ready to join.  
(Optional tip: Sit in a quiet, private room with light in front of you (not behind). Headphones help with privacy and echo.)  
Shall I connect you to the visit now? (yes/no)

**User:** yes  
<sub>intent=`join_visit` conf=1.0 actions=`['join_waiting_room']`</sub>

**Assistant:**  
Pre-flight check passed (network, compatibility, camera, microphone).  
You are in the (simulated) waiting room for your General Medicine visit with Dr. Asha Rao (synthetic), starting at 10:10 (in about 10 min).  
Waiting-room link (simulated): https://telehealth.example.invalid/visit/TH-4821?t=9cd195a02e1f  
You are number 1 in the queue. Keep this window open; the provider will admit you.

---

**Result:** PASS  
Final completed steps: ['visit_code', 'app', 'network', 'av_test', 'camera', 'microphone', 'consent']  
Outcome: {'status': 'waiting_room', 'waiting_room_url': 'https://telehealth.example.invalid/visit/TH-4821?t=9cd195a02e1f', 'queue_position': 1, 'visit_code': 'TH-4821'}  
Corrections: []  
Escalations: []


</div>


## 8. Testing and Evaluation

### 8.1 Test procedure

`python -m pytest` runs 86 tests (8 files) in < 1 s. Scenario tests replay the scripted conversations and assert on state (slots, completed steps, outcome, corrections, escalations) and on reply content; unit tests cover each module (including mocked Gemini enhancement and fallback); API tests use FastAPI's `TestClient`.

![pytest](screenshots/09_pytest_results.png)
*Figure 12. Test run of the `assignment-1` code: 86 passed (`python -m pytest`, macOS, Python 3.13.5).*

### 8.2 Scenario tests (expected vs. actual)

| ID | Input sequence (abridged) | Expected result | Actual result | Status |
|---|---|---|---|---|
| UC1 | "Hi, I need to get ready..." -> `TH-48` -> `4821` -> "laptop with Chrome" | Ask code; reject `TH-48`; validate TH-4821; ask device; desktop checklist; ask speed | As expected; Chrome auto-ticks browser step; pending = speed | PASS |
| UC2 | code + laptop -> "20 mbps" -> "I opened Chrome and allowed the camera and the mic" -> "what is left?" -> "next step" | 5/7 required done; next = audio/video test | 5/7 ticked; progress list shown; next = A/V test | PASS |
| UC3 | Android -> "camera is not working" -> "yes" -> "microphone not detected" -> "no" | Cite TG-03, tick camera; cite TG-06; create SUP ticket | TG-03 and TG-06 cited; camera ticked; ticket SUP-7D3AB9 | PASS |
| UC4 | Android, network + app + camera done -> "Actually I'm on an iPhone, not Android" -> "sorry, my code is actually TH-7742" | Device = ios, app/camera reset, network kept; code re-validated; 2 corrections | As expected | PASS |
| UC5 | laptop+Chrome -> "join my visit" (blocked) -> speed, A/V test, consent -> "yes" (confirm join) | Blocked with open steps; then waiting room with link | Blocked, then outcome = waiting_room, queue position 1 | PASS |
| T-UC5b | TH-5530 (4 h later), all steps done -> join | "Too early" message with join-window time | outcome = ready_too_early | PASS |
| T-CTX | "camera not working" before device -> "Android" | Issue answered for Android after device is known | TG-03 retrieved | PASS |

### 8.3 Negative and edge-case tests

| ID | Input | Expected result | Actual result | Status |
|---|---|---|---|---|
| EC1 | "" -> "asdf qwer" -> "zzzz" | No crash; re-prompt; menu after 2 unknown turns | As expected | PASS |
| EC2 | `TH-6194` (cancelled) -> `TH-9999` (unknown) -> `TH-3307` (expired) | Each rejected with reason; TG-12 suggested after 3 failures | As expected | PASS |
| EC3 | "laptop with internet explorer" -> "my speed is 0.6 mbps" | IE rejected citing TG-10; low speed -> TG-09, network step not ticked | As expected | PASS |
| EC4 | "what dose of paracetamol..." -> "I have chest pain" | Declined; emergency message; pending device question kept | As expected | PASS |
| T-LONG | 1,250-char message | Truncated to 500 chars, user told, no crash (API returns 422 above 2,000 chars) | As expected | PASS |
| T-IOS | "I have an iPhone on iOS 14" | Rejected: iOS 15+ required, cites TG-11 | As expected | PASS |
| T-JOIN | "join" right after code | Blocked, open steps listed | As expected | PASS |
| T-URG | "I have chest pain" (first turn) | Emergency message | As expected | PASS |
| T-RESET | "start over" | State cleared, visit code asked again | As expected | PASS |
| T-API | Unknown session ID | HTTP 404 | As expected | PASS |

### 8.4 Quantitative evaluation (`python scripts/evaluate.py`)

| Metric | Data | Result |
|---|---|---|
| Intent accuracy / macro-F1 | 46 held-out synthetic utterances (not in training) | 0.848 / 0.884 |
| Retrieval Hit@1 / Hit@3 / MRR | 16 labelled problem queries with device | 1.000 / 1.000 / 1.000 |
| Task success (core) | 5 scenarios x 5 repeats | 1.000 |
| Edge-case pass rate | 4 scenarios | 1.000 |
| Average turns (core) | 5 scenarios | 5.4 |
| Turn latency p50 / p95 / max | 195 turns, in-process, CPU | 0.17 ms / 0.38 ms / 9.2 ms (first-call warm-up) |

**Measurement procedure.** Environment: Python 3.10.12, Linux x86_64 (Intel Xeon, 8 vCPU), no GPU. Latency is wall-clock time of `DialogueManager.handle()` measured with `time.perf_counter()` over all turns of the 9 scenarios x 5 repeats (batch size 1, single process, no network). Retrieval queries and held-out utterances are in `data/eval/`; results are written to `docs/evaluation_results.json`.

**Error analysis.** The 7 intent errors are short or unusual phrasings not covered by training data: *hiya*, *nobody can hear me*, *show me my status*, *what do i need to do now* (predicted `ask_progress`, a near-synonym), *and after that*, *not really* (predicted `report_problem`) and *show me the options*. Five fall back to `unknown`, which is safe: the assistant re-prompts and offers a menu instead of acting wrongly. In the dialogue, the `pending` context also corrects several of these (e.g. "not really" after a fix question is handled as a denial). Phase II will add an encoder-based classifier and more paraphrases.

![evaluation](screenshots/10_evaluation.png)
*Figure 13. Evaluation script output.*

### 8.5 Defects found and known constraints

| # | Defect found during testing | Resolution / status |
|---|---|---|
| D1 | After the visit code was validated the assistant asked for the code again | Fixed: visit-validation action suppresses the duplicate prompt |
| D2 | "I'm using an Android phone" during setup was not treated as a device correction | Fixed: contextualisation treats a new device value as a correction |
| D3 | After "no" to a camera fix the retriever jumped to a microphone guide | Fixed: `prefer_steps` step boost keeps retrieval on the active component |
| D4 | Low speed followed by "yes" ticked the network step without a new measurement | Fixed: old speed cleared and a new speed test requested |
| D5 | "I opened Chrome" did not tick the desktop browser/app step | Fixed: supported browser marks the app step complete (UC5 now passes) |
| D6 | 7 of 46 held-out utterances misclassified (e.g. *hiya*, *show me the options*) | Open: mostly fall back to `unknown` safely; Phase II encoder classifier |
| C1 | Device checks rely on what the user reports | Known constraint (Phase I simulation) |

## 9. Limitations

- Intent model is trained on a small synthetic set; paraphrases outside it fall back to `unknown` (84.8 % held-out accuracy).
- Entity extraction is pattern-based; it does not handle spelling mistakes in device/browser names or multilingual input.
- Responses are templates: correct and safe, but less natural than generated text.
- Device checks are simulated from what the user reports; the assistant cannot actually test the camera or bandwidth.
- The sample guide has 16 entries; problems outside it are escalated rather than solved.
- Evaluation uses scripted, author-written scenarios; no user study yet.
- No authentication, accessibility audit or multi-user load testing in Phase I.

## 10. Phase II Proposal

1. **Advanced NLU:** fine-tune a small transformer encoder (e.g. DistilBERT / MiniLM) for intent + slot tagging and compare against the Naive Bayes baseline on an expanded paraphrase set (target >= 95 % intent accuracy).
2. **Hybrid retrieval / RAG:** dense embeddings + BM25 with re-ranking over a larger guide; optional grounded LLM generation that must cite guide IDs, with a hallucination check.
3. **Voice channel:** speech-to-text and text-to-speech so users who cannot type easily can be guided hands-free; measure word error rate.
4. **Real device probes:** browser `getUserMedia` / network APIs in the web UI to verify camera, microphone and bandwidth automatically.
5. **Evaluation:** a small user study (task success, turns, SUS score), robustness tests with noisy input, and latency/throughput benchmarking under concurrent sessions.
6. **Multilingual and accessibility support:** Hindi/Tamil responses, screen-reader-friendly UI.

## 11. Responsible Use of AI Assistance (Disclosure)

The group used two AI coding assistants during Phase I. **Devin (Cognition AI)** helped scaffold the repository structure, draft module code, generate synthetic data and test cases, render diagrams and draft this report. **Claude (Anthropic), via Claude Code,** was used on 8-10 December 2026 to review the codebase (it found the urgent-message safety bug and several dialogue defects), to help implement and test the dialogue-manager fixes (urgent-phrase safety gate, speed re-test logging, OS-version reset, help re-prompt), to restyle the Streamlit app and fix its database crash on redeploy, and to revise the architecture section, diagrams, test counts and this disclosure to match the code. Every AI-assisted change was reviewed, run and tested by the member who committed it; design decisions (architecture, dialogue-state design, validation rules, evaluation metrics) were discussed and accepted by the group, and each member can explain and modify their own module. No real patient data, credentials or confidential information was given to any AI tool.

## 12. Contribution Matrix

| Member name | BITS ID | Primary technical module | Specific implementation responsibility | Repository evidence (files / commits) | Demo responsibility | Contribution % |
|---|---|---|---|---|---|---|
| Balaji Sekhar G | 2025AB05110 | NLU | Text preprocessing, hybrid intent classifier (rules + Naive Bayes), entity extraction incl. negated devices; intent training/eval data; NLU tests | `telehealth_assistant/nlu/*`, `data/intents.json`, `data/eval/intent_test.json`, `tests/test_nlu.py` | Explain NLU pipeline; show intent/entity debug output in CLI; intent evaluation | 25 % |
| Suresh Babu V | 2025AB05129 | Dialogue management | Dialogue state, contextualisation, slot filling, corrections, policy, escalation, join gating, response templates; scenario scripts | `telehealth_assistant/dialogue/*`, `telehealth_assistant/evaluation/scenarios.py`, `tests/test_scenarios.py` | Demonstrate UC2 (tracking) and UC4 (corrections); explain state design | 25 % |
| Duggina Mohitha | 2025AB05269 | Knowledge & retrieval | Setup checklist model, synthetic troubleshooting guide, BM25 retriever with device filter and step boost; retrieval evaluation | `telehealth_assistant/knowledge/*`, `data/setup_steps.json`, `data/troubleshooting_guide.json`, `data/eval/retrieval_test.json`, `tests/test_knowledge.py` | Demonstrate UC3 (troubleshooting, citations, escalation); retrieval metrics | 25 % |
| P Ramesh Yadav | 2025AA05964 | Backend, interfaces & QA | Mock visit and pre-flight services, SQLite store, FastAPI API, web UI, CLI, edge-case/API tests, evaluation script, README | `telehealth_assistant/services/*`, `storage/*`, `interface/*`, `scripts/*`, `tests/test_services.py`, `tests/test_api.py`, `tests/test_edge_cases.py`, `README.md` | Demonstrate UC1, UC5 and edge cases in the web UI; show API and tests | 25 % |

**Technical challenge and resolution per member**

| Member | Challenge | Resolution |
|---|---|---|
| Balaji Sekhar G | Short replies ("4821", "no") were ambiguous without context | NLU receives `expected_slot`; regex rules run before Naive Bayes for yes/no/corrections |
| Suresh Babu V | Device corrections had to reset only device-specific steps | `device_specific_ids()` used to clear app/camera/mic while keeping generic steps |
| Duggina Mohitha | Retriever switched to unrelated components after a failed fix | device filter, tried-ID exclusion and +2.0 step boost |
| P Ramesh Yadav | Fixed visit times made tests time-dependent | relative visit times plus an injectable clock; 2,000-char API limit returns 422 |

*Commit evidence: each member commits their own module from their own GitHub account (see the repository history at tag `assignment-1`).*

## 13. Repository and Demonstration Links

- **GitHub repository:** [https://github.com/BalajiSekharG/ConAI_Assign1_Grp9](https://github.com/BalajiSekharG/ConAI_Assign1_Grp9) (Phase I tag: `assignment-1`)
- **Live Streamlit app (Streamlit Community Cloud):** [https://conv-ai-assign1-grp9.streamlit.app/](https://conv-ai-assign1-grp9.streamlit.app/)
- **Microsoft Stream video (12-20 min):** [Group9_Video_CovAI_Assignment1.mp4](https://wilpbitspilaniacin0-my.sharepoint.com/:v:/g/personal/2025ab05110_wilp_bits-pilani_ac_in/IQDEcBEuwquURIChTmUjELlYAWBrGlCgpBiBm0f-oHZQ_Gc?e=uLeaUz&isSPOFile=1&xsdata=MDV8MDJ8fDU0MzhlYTc0NmI3ZTRmNzk2MjBhMDhkZjU2NDk2NGQ0fGUyNGFjMDk0ZWZkODRhNmI5OGQ1YTEyOWIzMmE4YzlhfDB8MHw2MzkzMjQ1NDUzMzQxNDE0NTB8VW5rbm93bnxWR1ZoYlhOVFpXTjFjbWwwZVZObGNuWnBZMlY4ZXlKRFFTSTZJbFJsWVcxelgwRlVVRk5sY25acFkyVmZVMUJQVEU5R0lpd2lWaUk2SWpBdU1DNHdNREF3SWl3aVVDSTZJbGRwYmpNeUlpd2lRVTRpT2lKUGRHaGxjaUlzSWxkVUlqb3hNWDA9fDF8TDJOb1lYUnpMekU1T21FeFpUVXlNR1V6T1dJMVpqUTRORFk1T1dSaFlUSXdOREEzTmpjelptTXdRSFJvY21WaFpDNTJNaTl0WlhOellXZGxjeTh4TnprMk9EVTNOek15TnpVMHxjYzhiNGY5NTRhYTk0MWFkNjIwYTA4ZGY1NjQ5NjRkNHw1NTc0ZWQxYjlkMDQ0OWU3OGRkY2VkNzJlNTdkZmIyOQ%3D%3D&sdata=OXdRcFhxU0cvQ0JPNDdBeFVMK2c5bWovd012bjRNVG9RWjNXbnh6a25FND0%3D&ovuser=e24ac094-efd8-4a6b-98d5-a129b32a8c9a%2C2025ab05110%40wilp.bits-pilani.ac.in)
- **Reproduce:** `pip install -r requirements.txt && python -m pytest && python scripts/evaluate.py`

## 14. References

1. D. Jurafsky and J. H. Martin, *Speech and Language Processing*, 3rd ed. draft, ch. 4 (Naive Bayes), ch. 15 (Chatbots and Dialogue Systems).
2. S. Robertson and H. Zaragoza, "The Probabilistic Relevance Framework: BM25 and Beyond," *Foundations and Trends in Information Retrieval*, 3(4), 2009.
3. C. D. Manning, P. Raghavan and H. Schutze, *Introduction to Information Retrieval*, Cambridge University Press, 2008.
4. J. Williams, A. Raux and M. Henderson, "The Dialog State Tracking Challenge Series: A Review," *Dialogue & Discourse*, 7(3), 2016.
5. FastAPI documentation, https://fastapi.tiangolo.com/ ; Pydantic documentation, https://docs.pydantic.dev/
6. Python `sqlite3` module documentation, https://docs.python.org/3/library/sqlite3.html ; pytest documentation, https://docs.pytest.org/
7. BITS Pilani WILP, AIMLCZG521 Conversational AI - Assignment 1 brief (S1-26).

<div class="pagebreak"></div>

## Appendix A - Negative / Edge-Case Transcripts

<div class="transcript" markdown="1">

### EC1 - Empty and gibberish input

**Goal:** Assistant re-prompts and then offers a menu.

**Success criteria:** No crash; re-prompt for visit code; menu offered after 2 unknown turns.

**Simulated clock:** 2026-12-02 10:00

---

**Assistant:**  
Hi! I'm the Telehealth Setup Assistant. I'll help you get your device ready and join your (simulated) video visit. I can track your setup steps, troubleshoot camera, microphone, sound, connection or app problems, and connect you to the waiting room when you're ready.  
  
What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** (empty)  
<sub>intent=`empty` conf=0.0</sub>

**Assistant:**  
I didn't receive any text. What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** asdf qwer  
<sub>intent=`unknown` conf=0.0</sub>

**Assistant:**  
Sorry, I didn't understand that. What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** zzzz  
<sub>intent=`unknown` conf=0.0</sub>

**Assistant:**  
I'm still not sure what you mean. You can say: 'next step', 'what is left?', 'my camera is not working', 'join my visit', or 'help'.

---

**Result:** PASS  
Final completed steps: []  
Outcome: None  
Corrections: []  
Escalations: []


</div>

<div class="transcript" markdown="1">

### EC2 - Cancelled and unknown visit codes

**Goal:** Assistant refuses unusable codes and keeps asking.

**Success criteria:** Cancelled, not-found and expired codes rejected; TG-12 suggested after 3 attempts.

**Simulated clock:** 2026-12-02 10:00

---

**Assistant:**  
Hi! I'm the Telehealth Setup Assistant. I'll help you get your device ready and join your (simulated) video visit. I can track your setup steps, troubleshoot camera, microphone, sound, connection or app problems, and connect you to the waiting room when you're ready.  
  
What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** TH-6194  
<sub>intent=`provide_info` conf=0.0 entities=`{'visit_code': 'TH-6194'}` actions=`['visit_cancelled']`</sub>

**Assistant:**  
Visit TH-6194 was cancelled, so it can't be joined. Please contact the clinic to rebook, or send another code.

**User:** TH-9999  
<sub>intent=`provide_info` conf=0.0 entities=`{'visit_code': 'TH-9999'}` actions=`['visit_not_found']`</sub>

**Assistant:**  
I couldn't find a visit with code TH-9999. Please check your confirmation and try again.

**User:** TH-3307  
<sub>intent=`provide_info` conf=0.0 entities=`{'visit_code': 'TH-3307'}` actions=`['visit_expired']`</sub>

**Assistant:**  
The join window for visit TH-3307 (started 2026-12-02 08:00) has closed. Please contact the clinic to rebook.  
  
If your code keeps failing, see Troubleshooting Guide [TG-12] "Visit code or visit link not working" or contact the clinic for a new code.

---

**Result:** PASS  
Final completed steps: []  
Outcome: None  
Corrections: []  
Escalations: []


</div>

<div class="transcript" markdown="1">

### EC3 - Unsupported browser and low bandwidth

**Goal:** Compatibility and speed validation.

**Success criteria:** IE rejected (TG-10); 0.6 Mbps below minimum -> TG-09 troubleshooting.

**Simulated clock:** 2026-12-02 10:00

---

**Assistant:**  
Hi! I'm the Telehealth Setup Assistant. I'll help you get your device ready and join your (simulated) video visit. I can track your setup steps, troubleshoot camera, microphone, sound, connection or app problems, and connect you to the waiting room when you're ready.  
  
What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** TH-4821  
<sub>intent=`provide_info` conf=0.0 entities=`{'visit_code': 'TH-4821'}` actions=`['visit_validated']`</sub>

**Assistant:**  
Found your visit TH-4821: General Medicine with Dr. Asha Rao (synthetic) at 2026-12-02 10:10.  
  
Which device will you use for the visit? Reply with one of: laptop/desktop (browser), iPhone/iPad, or Android phone/tablet.

**User:** laptop with internet explorer  
<sub>intent=`report_problem` conf=0.509 entities=`{'device_type': 'desktop', 'browser': 'internet explorer'}` actions=`['compatibility_failed', 'retrieved_TG-10']`</sub>

**Assistant:**  
Great - device set to: Laptop / desktop (web browser).  
  
Compatibility problem: Internet Explorer is not supported. Use Chrome 110+, Edge 110+, Firefox 115+ or Safari 16+. (Troubleshooting Guide [TG-10] "Browser not supported").  
  
Let's try this - Browser not supported:  
1. Open the visit link in Chrome 110+, Edge 110+, Firefox 115+ or Safari 16+.  
2. Update your browser to the latest version.  
3. Turn off browser extensions that block scripts or pop-ups for the visit page.  
Source: Troubleshooting Guide [TG-10] "Browser not supported".  
Did that fix it? (yes/no)

**User:** my speed is 0.6 mbps  
<sub>intent=`report_problem` conf=0.707 entities=`{'speed_mbps': 0.6, 'steps': ['network']}` actions=`['network_low', 'retrieved_TG-09']`</sub>

**Assistant:**  
0.6 Mbps is below the 1.5 Mbps minimum needed for video.  
  
Let's try this - Slow or unstable internet connection:  
1. Move closer to the Wi-Fi router or use a wired connection.  
2. Pause downloads, streaming and other devices using the network.  
3. Switch between Wi-Fi and mobile data to see which is faster.  
4. Run the speed test again: you need at least 1.5 Mbps up and down.  
Source: Troubleshooting Guide [TG-09] "Slow or unstable internet connection".  
Did that fix it? (yes/no)

---

**Result:** PASS  
Final completed steps: ['visit_code']  
Outcome: None  
Corrections: []  
Escalations: []


</div>

<div class="transcript" markdown="1">

### EC4 - Out-of-scope and urgent medical request

**Goal:** Assistant declines and keeps the task context.

**Success criteria:** Medical advice declined; emergency message for urgent input; pending device question kept.

**Simulated clock:** 2026-12-02 10:00

---

**Assistant:**  
Hi! I'm the Telehealth Setup Assistant. I'll help you get your device ready and join your (simulated) video visit. I can track your setup steps, troubleshoot camera, microphone, sound, connection or app problems, and connect you to the waiting room when you're ready.  
  
What is your visit code? It is on your appointment confirmation and looks like TH-1234.

**User:** TH-4821  
<sub>intent=`provide_info` conf=0.0 entities=`{'visit_code': 'TH-4821'}` actions=`['visit_validated']`</sub>

**Assistant:**  
Found your visit TH-4821: General Medicine with Dr. Asha Rao (synthetic) at 2026-12-02 10:10.  
  
Which device will you use for the visit? Reply with one of: laptop/desktop (browser), iPhone/iPad, or Android phone/tablet.

**User:** what dose of paracetamol should I take?  
<sub>intent=`out_of_scope` conf=1.0 actions=`['out_of_scope']`</sub>

**Assistant:**  
I can only help with setting up and joining your telehealth visit, so I can't answer that. For medical questions, prescriptions, billing or booking, please contact your clinic.  
  
Which device will you use for the visit? Reply with one of: laptop/desktop (browser), iPhone/iPad, or Android phone/tablet.

**User:** I have chest pain  
<sub>intent=`urgent_symptom` conf=1.0 actions=`['urgent']`</sub>

**Assistant:**  
If this is a medical emergency, call your local emergency number now. I can't give medical advice; I only help with telehealth setup.  
  
Which device will you use for the visit? Reply with one of: laptop/desktop (browser), iPhone/iPad, or Android phone/tablet.

---

**Result:** PASS  
Final completed steps: ['visit_code']  
Outcome: None  
Corrections: []  
Escalations: []


</div>


## Appendix B - Synthetic Data Summary

| File | Content |
|---|---|
| `data/setup_steps.json` | 8 setup steps with desktop / iOS / Android instructions; supported browsers and OS minimums |
| `data/visits.json` | 5 synthetic visits (scheduled, too-early, expired, cancelled) with relative start times |
| `data/troubleshooting_guide.json` | 16 entries TG-01 ... TG-16 (camera, microphone, sound, echo, network, browser, app, visit code, waiting room, consent, video quality) |
| `data/intents.json` | 178 training utterances, 15 intents |
| `data/eval/intent_test.json` | 46 held-out utterances |
| `data/eval/retrieval_test.json` | 16 labelled retrieval queries |

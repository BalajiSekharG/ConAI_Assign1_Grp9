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

**Microsoft Stream demonstration:** `<MICROSOFT_STREAM_URL>`

**Date of submission:** 09-Dec-2026

</div>

<div class="pagebreak"></div>

## Abstract

Patients often miss the start of a telehealth consultation because of device problems: a camera that is blocked by a permission setting, a microphone that is not selected, an outdated browser or a slow connection. We built a task-oriented conversational assistant that walks a patient or caregiver through a device-specific setup checklist, remembers which steps are already done across turns, troubleshoots problems using a (synthetic) sample troubleshooting guide with cited sources, raises a simulated support ticket when the guide does not help, and finally places the user in a simulated waiting room once all required steps and a pre-flight check pass. The system uses a modular pipeline: rule-assisted Naive Bayes intent classification, rule-based entity extraction, an explicit dialogue state with slot filling and corrections, BM25 retrieval over the guide, mock visit and device-check services, SQLite session persistence and three interfaces (REST API, web chat UI and CLI). On our Phase I evaluation, the system completes all five core scenarios (5 x 5 repeated runs, 100 % task success, 5.4 turns on average), passes all four negative/edge scenarios and 64 automated tests, reaches 0.848 intent accuracy (macro-F1 0.884) on 46 held-out utterances and Hit@1 = 1.0 on 16 retrieval queries, with median turn latency below 1 ms on a CPU. All data is synthetic; the assistant gives no medical advice.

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

![Architecture](../diagrams/architecture.png)

The system is a modular pipeline. Each interface (web UI via REST, CLI) calls `AssistantService`, which loads the session's `DialogueState` from SQLite, calls `DialogueManager.handle()` and saves the new state and the turn log. The dialogue manager calls the NLU components, consults the checklist and retriever, calls the mock visit and pre-flight services, and renders a template response.

### 3.2 User-to-response pipeline

![Pipeline](../diagrams/pipeline.png)

### 3.3 Dialogue state machine

![State machine](../diagrams/states.png)

### 3.4 Component responsibilities and data stores

| Component | File(s) | Responsibility |
|---|---|---|
| Preprocessor | `nlu/preprocess.py` | Unicode normalisation, lower-casing, contraction expansion, tokenisation, light stemming, synonym canonicalisation (e.g. *webcam -> camera*, *mic -> microphone*), 500-char truncation |
| Intent classifier | `nlu/intent_classifier.py` | High-precision regex rules (corrections, yes/no, greetings, out-of-scope/urgent) then multinomial Naive Bayes (unigrams + bigrams + negation flag, Laplace alpha = 0.5); `unknown` below 0.40 confidence |
| Entity extractor | `nlu/entities.py` | Visit code (`TH-1234`, `th 1234`, bare digits when expected), invalid codes, device + negated device, browser + version, OS version, speed (Mbps/Kbps), step mentions |
| Dialogue state | `dialogue/state.py` | Slots, completed steps, pending question, active issue + tried guide IDs, corrections, escalations, counters, outcome, recent history; JSON-serialisable |
| Dialogue manager | `dialogue/manager.py` | Contextualisation, slot filling, validation, correction handling, intent policy, escalation, join gating |
| Response templates | `dialogue/responses.py` | Deterministic NLG (checklists, next-step instructions, fix steps with citation) |
| Checklist | `knowledge/checklist.py` + `data/setup_steps.json` | 8 steps with device-specific instructions, progress and next-step selection |
| Retriever | `knowledge/retriever.py` + `data/troubleshooting_guide.json` | BM25 (k1 = 1.5, b = 0.75) with title/keyword field boosting, device filter and +2.0 step boost |
| Visit service | `services/visit_service.py` + `data/visits.json` | Synthetic schedule (relative times), status/join-window checks, simulated waiting-room link |
| Pre-flight check | `services/device_check.py` | Browser/OS compatibility, speed threshold, camera/mic state |
| Session store | `storage/session_store.py` | SQLite tables `sessions(session_id, state_json, updated_at)` and `turns(id, session_id, role, text, intent, confidence, created_at)` |
| Interfaces | `interface/api.py`, `cli.py`, `static/index.html`, `streamlit_app.py` | FastAPI REST, browser chat with live checklist sidebar, Streamlit chat app, terminal chat |

### 3.5 Module interfaces

| Module (owner) | Public interface | Input -> output |
|---|---|---|
| NLU (Balaji) | `preprocess(text, max_chars=500)`; `HybridIntentClassifier.predict(text)`; `EntityExtractor.extract(text, expected_slot)` | raw text -> `Preprocessed` tokens; `IntentPrediction(intent, confidence, source)`; `Entities` (visit code, device, browser, versions, speed, steps) |
| Dialogue (Suresh) | `DialogueManager.handle(state, text)`; `DialogueManager.summary(state)`; `DialogueState.to_dict()/from_dict()` | current state + user text -> `TurnResult(reply, intent, confidence, entities, actions)` and updated state |
| Knowledge (Mohitha) | `SetupChecklist.steps_for(device)`, `.next_step(device, completed)`, `.progress(device, completed)`; `GuideRetriever.search(query, device, top_k, exclude, prefer_steps)` | device + completed steps -> next `Step` / progress; query -> ranked `RetrievalHit(entry, score)` |
| Services & storage (Ramesh) | `VisitService.lookup(code)`, `.join(code, session_id)`; `run_preflight(...)`; `SessionStore.load/save/log_turn/transcript` | code -> `VisitLookup` / `JoinResult`; device facts -> `CheckResult` list; session ID <-> JSON state in SQLite |
| Interfaces (Ramesh) | `AssistantService.start_session()`, `.chat(session_id, message)`; REST `POST /sessions`, `POST /chat`, `GET /sessions/{id}`, `GET /sessions/{id}/transcript`; CLI; Streamlit app (`streamlit run streamlit_app.py`) | HTTP / terminal text -> JSON reply with intent, confidence and state summary |

## 4. Technology Decisions and Justification

| Decision | Alternatives considered | Why we chose it (Phase I) |
|---|---|---|
| **Hybrid rules + Naive Bayes** for intents (implemented from scratch) | Fine-tuned BERT/DistilBERT, LLM prompting, Rasa DIET | Small synthetic dataset (178 utterances, 15 intents); NB trains in milliseconds, is fully explainable and reproducible without GPU or API keys. Rules give near-perfect precision for short turns ("no", "actually ... not ...") where bag-of-words is weak. A transformer encoder is planned for Phase II. |
| **Rule-based entity extraction** | CRF / spaCy NER | Entities are highly structured (codes, versions, speeds) and enumerable (devices, browsers); regex + gazetteers are precise and testable. |
| **Explicit frame-based dialogue state + hand-written policy** | End-to-end neural/LLM dialogue | The task has hard constraints (cannot join before steps are done, join window, escalation rule) that must be guaranteed and auditable in a healthcare-adjacent setting. |
| **BM25 retrieval with citations** | Dense embeddings, LLM RAG | Guide is small and keyword-rich; BM25 is deterministic, needs no model download, and lets us cite the exact entry. Dense/hybrid retrieval is a Phase II comparison. |
| **Template NLG** | LLM generation | No hallucination risk; every instruction comes from the curated guide or checklist. |
| **FastAPI + static HTML/JS UI + Streamlit UI + CLI** | Flask, Gradio | FastAPI gives typed request validation (e.g. 422 for > 2000-char payloads) and auto Swagger docs; a dependency-free static UI keeps the install small. |
| **SQLite persistence** | Redis, in-memory dict | Zero-configuration, file-based, survives restarts, enables transcripts for evaluation. |
| **Mock services with relative time** | Real scheduling API | Required by the brief (no real external actions); relative offsets keep the demo working at any time; tests inject a fixed clock. |

## 5. Dialogue-State Design

```text
DialogueState
  session_id, turn_count
  slots:            visit_code, device_type, browser, browser_version, os_version, speed_mbps
  visit:            {code, provider, department, start, status}          # result of lookup
  completed_steps:  ordered list of step ids  (visit_code, network, app, camera, microphone,
                                               av_test, consent, location[optional])
  pending:          slot / question the assistant is waiting for
                    (visit_code | device_type | speed | resolution | confirm_join)
  last_suggested_step, checklist_shown
  active_issue:     {query, step, tried:[TG-ids], attempts}
  corrections:      [{slot, old, new, turn}]
  escalations:      [{ticket, issue, tried, device, visit_code}]
  invalid_code_attempts, unknown_streak
  outcome:          null | {type: waiting_room|ready_too_early, url, queue_position}
  history:          last N (user, assistant, intent) triples
```

**How context is carried.** (1) The `pending` field tells the NLU what is expected, so short replies are interpreted in context: `4821` becomes a visit code when `pending = visit_code`, `20` becomes a speed when `pending = speed`, and "yes/no" are routed to the troubleshooting outcome when `pending = resolution` or to joining when `pending = confirm_join`. (2) Low-confidence intents that carry entities are re-labelled `provide_info`. (3) "My camera is not working" before a device is known is stored as the active issue; once the device arrives, the retriever answers it for that device (test `test_context_carried_for_issue_without_device`).

**Corrections.** A correction rule (*actually / sorry / I meant / not X*) plus the negated-device tracker identifies the new value. Changing the device removes only device-specific steps (`app`, `camera`, `microphone`, `av_test`) and keeps generic progress (`visit_code`, `network`, `consent`); changing the code re-runs the lookup. Each change is appended to `corrections`.

**Missing and invalid information.** The policy always asks for the first missing prerequisite (visit code -> device -> next step). Validation failures produce a specific reason and keep the same pending question; after 3 invalid codes the assistant points to guide entry TG-12. Below 1.5 Mbps the network step stays open and the network guide (TG-09) is offered; after a "yes" the user must re-run the speed test.

## 6. Implementation

- **Language/runtime:** Python 3.10.12; no ML libraries (classifier and BM25 implemented in ~250 lines).
- **Libraries:** FastAPI 0.119.1, Starlette 0.48.0, Streamlit 1.65.0, Pydantic 2.x, Uvicorn 0.x, pytest 8.3.4, httpx 0.28.1 (versions pinned in `requirements.txt`).
- **Model identifiers:** `NaiveBayesIntentClassifier(alpha=0.5)` trained on `data/intents.json` at start-up; `GuideRetriever(k1=1.5, b=0.75, min_score=1.0, step_boost=2.0)` over `data/troubleshooting_guide.json` (16 entries). The Streamlit front-end also supports an optional **LLM-enhanced (Gemini)** default mode (`gemini-2.5-flash` via `GeminiEnhancer`, grounded in the deterministic dialogue state and guide citations) with **Rule-based (offline)** as the secondary option and automatic fallback when `GEMINI_API_KEY` is unset.
- **Size:** ~2,300 lines of Python across 7 sub-packages, 6 synthetic JSON data files, 70 tests.
- **Run:** `python -m uvicorn telehealth_assistant.interface.api:app` (web UI at `http://127.0.0.1:8000`, Swagger at `/docs`) or `python -m telehealth_assistant --debug` (CLI).
- **Safety:** inputs truncated to 500 characters (API rejects > 2,000 with 422), generic error handler returns a safe message, no secrets (`.env.example` only), all names, visits and URLs are fictional (`telehealth.example.invalid`).

### 6.1 Screenshots

![Web UI - start](../screenshots/01_web_ui_start.png)
*Figure 4. Web UI at session start.*

![UC1](../screenshots/02_uc1_missing_info.png)
*Figure 5. UC1 - invalid code rejected, bare number accepted, device collected.*

![UC3](../screenshots/03_uc3_troubleshooting_citation.png)
*Figure 6. UC3 - device-specific troubleshooting with guide citation [TG-03]; the sidebar shows tracked progress.*

![UC4](../screenshots/04_uc4_correction.png)
*Figure 7. UC4 - device correction resets device-specific steps and keeps generic progress.*

![UC5 blocked](../screenshots/05_uc5_join_blocked.png)
*Figure 8. UC5 - join blocked until the consent step is done.*

![UC5 waiting room](../screenshots/06_uc5_waiting_room.png)
*Figure 9. UC5 - pre-flight passed, simulated waiting room joined (actionable outcome).*

![API docs](../screenshots/07_api_docs.png)
*Figure 10. REST API (Swagger UI).*

![CLI](../screenshots/08_cli_demo.png)
*Figure 11. CLI with `--debug` showing intent, entities and state per turn.*

![Streamlit](../screenshots/11_streamlit_ui.png)
*Figure 11b. Streamlit UI (`streamlit run streamlit_app.py`, deployed at https://conv-ai-assign1-grp9.streamlit.app/) calling the same `AssistantService`: checklist sidebar and troubleshooting with citation.*

## 7. Conversation Transcripts

The transcripts below are generated by `python scripts/run_scenarios.py` against the real dialogue manager with a fixed simulated clock (2026-12-02 10:00). The grey line under each user turn shows the NLU output and system actions.

{{TRANSCRIPTS_CORE}}

## 8. Testing and Evaluation

### 8.1 Test procedure

`python -m pytest` runs 70 tests (8 files) in < 1 s. Scenario tests replay the scripted conversations and assert on state (slots, completed steps, outcome, corrections, escalations) and on reply content; unit tests cover each module (including mocked Gemini enhancement and fallback); API tests use FastAPI's `TestClient`.

![pytest](../screenshots/09_pytest_results.png)
*Figure 12. Test run: 70 passed.*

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

![evaluation](../screenshots/10_evaluation.png)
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

The group used an AI coding assistant (Devin, by Cognition AI) during Phase I to help scaffold the repository structure, draft code for the modules, generate synthetic data and test cases, render diagrams and draft this report. All AI-assisted output was reviewed, run and tested by the group; design decisions (architecture, dialogue-state design, validation rules, evaluation metrics) were discussed and accepted by the members, and each member is able to explain and modify the module assigned to them. No real patient data, credentials or confidential information was given to any AI tool. *(Groups should edit this paragraph so it accurately reflects how they used AI tools.)*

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
- **Microsoft Stream video (12-20 min):** `<MICROSOFT_STREAM_URL>`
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

{{TRANSCRIPTS_EDGE}}

## Appendix B - Synthetic Data Summary

| File | Content |
|---|---|
| `data/setup_steps.json` | 8 setup steps with desktop / iOS / Android instructions; supported browsers and OS minimums |
| `data/visits.json` | 5 synthetic visits (scheduled, too-early, expired, cancelled) with relative start times |
| `data/troubleshooting_guide.json` | 16 entries TG-01 ... TG-16 (camera, microphone, sound, echo, network, browser, app, visit code, waiting room, consent, video quality) |
| `data/intents.json` | 178 training utterances, 15 intents |
| `data/eval/intent_test.json` | 46 held-out utterances |
| `data/eval/retrieval_test.json` | 16 labelled retrieval queries |

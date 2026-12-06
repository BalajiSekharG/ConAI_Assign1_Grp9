<div class="cover" markdown="1">

# Demo Video Script and Module Theory

## Telehealth Setup Assistant - Phase I (Group 9)

Conversational AI (S1-26_AIMLCZG521) - Assignment 1

| # | Member | BITS ID | Module presented |
|---|---|---|---|
| 1 | Balaji Sekhar G | 2025AB05110 | Introduction + NLU (preprocessing, intent classification, entity extraction) |
| 2 | Suresh Babu V | 2025AB05129 | Dialogue state tracking, policy, corrections, response generation |
| 3 | Duggina Mohitha | 2025AB05269 | Knowledge base, checklist, BM25 troubleshooting retrieval, escalation |
| 4 | P Ramesh Yadav | 2025AA05964 | Mock services, persistence, API / web UI / CLI, testing & evaluation + conclusion |

</div>

## 0. Video plan (target 17-18 minutes, limit 12-20)

| Time | Segment | Presenter | On screen |
|---|---|---|---|
| 0:00 - 1:30 | Introduction: problem, users, scope, architecture | Balaji | Report cover, Figure 1 architecture diagram |
| 1:30 - 5:00 | Module 1 - NLU | Balaji | Code `nlu/`, CLI with `--debug`, evaluation output |
| 5:00 - 9:00 | Module 2 - Dialogue management | Suresh | Figure 3 state machine, web UI (UC1, UC2, UC4), `GET /sessions/{id}` |
| 9:00 - 12:30 | Module 3 - Knowledge & retrieval | Mohitha | Guide JSON, retriever code, web UI (UC3, EC3) |
| 12:30 - 16:30 | Module 4 - Backend, interfaces, testing | Ramesh | Web UI (UC5, edge cases), Swagger `/docs`, pytest, evaluation |
| 16:30 - 17:30 | Results, limitations, Phase II, AI disclosure | Ramesh | Report sections 8-11 |

**Recording rules from the brief**

- Each member turns the camera on (or shows face/ID) and says **name + BITS ID** before their part.
- Each member demonstrates **their own module** and explains **their own code**.
- Do not show any secrets. Everything in the project is synthetic, so the screen is safe to show.
- Upload to Microsoft Stream and put the link in the report (cover page and section 13).

**Setup before recording (one laptop is enough)**
```bash
pip install -r requirements.txt
python -m uvicorn telehealth_assistant.interface.api:app --port 8000   # terminal 1
# browser: http://127.0.0.1:8000  (web UI)   and   http://127.0.0.1:8000/docs  (API)
python -m telehealth_assistant --debug                                   # terminal 2 (CLI)
```
Restart the server just before recording so visit codes TH-4821 / TH-7742 are inside the join window (they start 10 / 5 minutes after server start; joining is allowed from 15 minutes before to 30 minutes after the start). If more than ~35 minutes pass, restart the server.

<div class="pagebreak"></div>

## 1. Introduction (Balaji Sekhar G, ~1.5 min)

### What to say

> "Hello, I am Balaji Sekhar G, BITS ID 2025AB05110, and this is Group 9. Our Phase I project is the **Telehealth Setup Assistant**, project number 9 in Appendix A.
>
> Patients often miss the start of a video consultation because of technical problems - the camera is blocked by a permission, the microphone is not selected, the browser is outdated, or the internet is slow. Our assistant is a **task-oriented conversational AI**: it has one clear goal - get the user's device ready and get them into the (simulated) waiting room.
>
> It does four things: it **tracks which setup steps are completed across turns**, it **asks for missing information** such as the visit code and device, it **troubleshoots problems using a sample troubleshooting guide and cites the source**, and it produces an **actionable outcome** - joining a simulated visit, or raising a simulated support ticket.
>
> All data is synthetic: the app 'CareConnect', the doctors and the visit codes are fictional, and the assistant never gives medical advice.
>
> Here is our architecture (show Figure 1). A message from the web UI or CLI goes to the AssistantService, which loads the dialogue state from SQLite. The dialogue manager calls the NLU, which I built, the knowledge and retrieval module built by Mohitha, and the mock services built by Ramesh. Suresh built the dialogue manager that ties these together. Then the state is saved and a reply is returned."

### Theory to know

- **Task-oriented vs open-domain dialogue:** task-oriented systems help a user complete a specific goal (book, order, set up) using slots and a policy; open-domain chatbots chat about anything. Ours is task-oriented.
- **Classic modular pipeline:** NLU -> Dialogue State Tracking (DST) -> Dialogue Policy -> Natural Language Generation (NLG), with a backend/knowledge base. We follow this pipeline because each part can be tested and explained, which matters in a healthcare-adjacent setting.

<div class="pagebreak"></div>

## 2. Module 1 - Natural Language Understanding (Balaji Sekhar G, ~3.5 min)

### 2.1 Theory

**Goal of NLU:** convert free text into a structured meaning: an **intent** (what the user wants) and **entities/slots** (the details).
Example: *"TH-4821, I'm on my laptop with Chrome"* -> intent `provide_info`, entities `{visit_code: TH-4821, device_type: desktop, browser: chrome}`.

**(a) Text preprocessing** (`nlu/preprocess.py`)

1. Unicode normalisation and lower-casing (so "Camera" = "camera").
2. Contraction expansion: *can't -> cannot*, *I'm -> I am* (keeps negation visible).
3. Tokenisation with a regular expression.
4. **Synonym canonicalisation:** *webcam/cam -> camera*, *mic -> microphone*, *wifi/connection -> internet*, *laptop/pc -> computer*. This shrinks the vocabulary so a small training set generalises.
5. Light suffix-stripping **stemming** (*working -> work*, *crashes -> crash*).
6. Stop-word removal for retrieval (kept for intent features).
7. Input truncated to 500 characters (robustness against very long input).

**(b) Intent classification - hybrid of rules + Multinomial Naive Bayes** (`nlu/intent_classifier.py`)

*Rules first (high precision):* regular expressions for short or special turns where a statistical model is weak - "yes/ok" -> `affirm`, "no/nope" -> `deny`, "actually ... / I meant ..." -> `correction`, "start over" -> `restart`, medical words like *dose, symptom, chest pain* -> `out_of_scope`.

*Naive Bayes second:* trained from scratch on 178 synthetic utterances for 15 intents.

- Features: unigrams + bigrams + a `__NEG__` flag if a negation word appears (so "camera **not** working" differs from "camera working").
- Bayes rule with the "naive" assumption that features are independent given the class:

```
P(intent | words)  ∝  P(intent) × Π  P(word_i | intent)

P(word | intent) = (count(word, intent) + α) / (total words in intent + α·|V|)      α = 0.5 (Laplace / additive smoothing)
```
- We compute in **log space** (sum of logs) to avoid numerical underflow, then apply **softmax** to turn scores into probabilities.
- **Confidence threshold 0.40:** if the best probability is below 0.40 the intent becomes `unknown` and the assistant asks again instead of guessing. This is a deliberate safety choice.

*Why Naive Bayes and not BERT?* Small dataset, trains in milliseconds, fully explainable, no GPU or API keys, reproducible. A transformer is planned for Phase II.

**(c) Entity extraction** (`nlu/entities.py`) - rule-based (regex + gazetteers/word lists):

- **Visit code** `TH-1234` (also "th 1234"; a bare "4821" is accepted only when the assistant is waiting for a code - **context-dependent extraction**). Malformed codes like `TH-48` are flagged as invalid.
- **Device:** iPhone/iPad -> `ios`, Android/Samsung -> `android`, laptop/PC/Chrome -> `desktop`; **negation-aware** ("iPhone, **not** Android" -> ios).
- **Browser + version** (Chrome 120), **OS version** (iOS 14), **speed** (18 Mbps, 600 kbps -> 0.6 Mbps), **setup-step mentions** (camera, microphone, consent ...).

### 2.2 Live demo (CLI with `--debug`)

Run `python -m telehealth_assistant --debug` and type:

| Type this | Point out in the debug line |
|---|---|
| `TH-4821, I'm on my laptop with Chrome` | intent `provide_info`, 3 entities extracted in one sentence |
| `my speed test shows 18 mbps` | speed entity 18.0, step `network` |
| `my camera is not working` | intent `report_problem` (negation feature), step `camera` |
| `yes` | intent `affirm`, source = rule, confidence 1.0 |
| `asdf qwer` | intent `unknown` (below 0.40) - safe fallback |

Then show `python scripts/evaluate.py` (intent part) and `python -m pytest tests/test_nlu.py`.

### 2.3 What to say (script)

> "My module is NLU. It turns text into an intent and entities. First the preprocessor normalises the text, expands contractions so that negation is not lost, maps synonyms like *webcam* to *camera*, and stems words. For intents we use a hybrid: high-precision regex rules for short turns like 'yes', 'no' and corrections, then a Multinomial Naive Bayes classifier that I implemented from scratch with unigram, bigram and negation features and Laplace smoothing. If confidence is below 0.40 we return 'unknown' rather than guess.
>
> Entities are extracted with regular expressions: visit codes, device type with negation handling, browser and OS version, speed and setup steps. As you can see in the debug output, one sentence gives three entities.
>
> On 46 held-out utterances the classifier reaches **84.8 % accuracy and 0.884 macro-F1**. Most errors are very short phrases such as 'hiya' that fall back to 'unknown', which is safe because the assistant simply asks again."

### 2.4 Likely questions

| Question | Answer |
|---|---|
| Why is it called *naive*? | It assumes words are independent given the intent; wrong in reality but works well for short texts. |
| Why smoothing? | Without it, one unseen word gives probability 0 and kills the whole product. |
| Why log probabilities? | Multiplying many small numbers underflows to 0; adding logs is stable. |
| Accuracy vs macro-F1? | Accuracy = share correct; macro-F1 = average F1 over intents, so rare intents count equally. |
| Why rules too? | "no" or "yes" has almost no features; rules give 100 % precision on such patterns. |

<div class="pagebreak"></div>

## 3. Module 2 - Dialogue Management (Suresh Babu V, ~4 min)

### 3.1 Theory

**Dialogue State Tracking (DST):** the *state* is the system's memory of the conversation - everything needed to decide the next action. We use a **frame-based (slot-filling) state** (`dialogue/state.py`):

```
slots:           visit_code, device_type, browser, browser_version, os_version, speed_mbps
completed_steps: visit_code, network, app, camera, microphone, av_test, consent (+ optional location)
pending:         what the assistant is waiting for  (visit_code | device_type | speed | resolution | confirm_join)
active_issue:    current problem + guide entries already tried
corrections, escalations, invalid_code_attempts, unknown_streak, outcome, history
```

**Dialogue policy:** decides the next system action from the state. Ours is a **rule-based (hand-crafted) policy** - deterministic and auditable, which is important because some constraints must *always* hold (you cannot join before the required steps are done).

**Key ideas implemented in `dialogue/manager.py`:**

1. **Context carry-over / contextual interpretation:** the `pending` field tells the system how to read short replies. "4821" is a visit code when the code is pending; "yes" means *the fix worked* when a troubleshooting answer is pending, but *connect me* when a join confirmation is pending.
2. **Slot filling with prompts for missing information:** always ask for the first missing prerequisite: visit code -> device -> next setup step.
3. **Validation:** malformed / unknown / cancelled / expired codes are rejected with a reason; the same question is kept.
4. **Corrections (state update):** "Actually I'm on an iPhone, not Android" changes `device_type`, **resets only device-specific steps** (app, camera, microphone, A/V test) and keeps generic progress (visit code, network, consent). Each correction is logged.
5. **Task tracking:** steps are ticked from free text and "what is left?" shows progress.
6. **Fallback / repair:** unknown input -> re-prompt; after 2 unknown turns -> offer a menu.
7. **NLG:** template-based responses (`dialogue/responses.py`) - no hallucination, every instruction comes from curated data.

Show **Figure 3 (state machine)**: ask visit code -> ask device -> checklist -> troubleshoot -> escalate / confirm join -> waiting room.

### 3.2 Live demo (web UI)

Click **New session** and type (sidebar shows the tracked state live):

| Type this | What to point out |
|---|---|
| `Hi, I need to get ready for my video visit` | Missing info -> asks for visit code |
| `TH-48` | Invalid format rejected, same question kept |
| `4821` | Short reply interpreted as a code because the code is pending |
| `I'm using an Android phone` | Device slot filled, Android-specific checklist |
| `speed test says 20 mbps` | Network step ticked |
| `I installed the app` | App step ticked, progress 3/7 |
| `what is left?` | Progress list from the state |
| `Actually I'm on an iPhone, not Android` | **Correction**: app/camera reset, network kept, iOS instructions |

Then open `http://127.0.0.1:8000/sessions/<session id>` (session id is in the top-right corner of the UI) to show the JSON state: slots, completed_steps, corrections.

### 3.3 What to say (script)

> "I am Suresh Babu V, BITS ID 2025AB05129. My module is dialogue management - the brain that keeps context. The state is a frame of slots plus the list of completed steps, the pending question, the active issue, and logs of corrections and escalations. It is saved after every turn, so context survives across turns and even server restarts.
>
> Watch: when I type just '4821', the system knows it is waiting for a visit code, so it reads it as TH-4821. When I say 'Actually I'm on an iPhone, not Android', the correction handler updates the device, resets only the steps that depend on the device, and keeps my internet check. Here is the JSON state with the correction logged.
>
> The policy is rule-based on purpose: requirements such as 'no join before setup is complete' must always hold, and a deterministic policy guarantees that and is easy to test. All five core scenarios succeed in 5 out of 5 repeated runs, with 5.4 turns on average."

### 3.4 Likely questions

| Question | Answer |
|---|---|
| What is a slot? | A named piece of information the task needs (visit code, device). |
| Rule-based vs learned policy? | Rules: predictable, need no data, easy to verify. Learned (RL / supervised): flexible but needs data and is hard to guarantee. Phase I needs guarantees. |
| How is context stored? | `DialogueState` serialised to JSON in SQLite, keyed by session id. |
| How do you handle a user changing their mind? | Correction intent + negated-entity detection; old value replaced, dependent steps reset, change logged. |
| What if the user asks something unrelated? | Out-of-scope reply, then the pending question is repeated so the task resumes. |

<div class="pagebreak"></div>

## 4. Module 3 - Knowledge Base and Troubleshooting Retrieval (Duggina Mohitha, ~3.5 min)

### 4.1 Theory

**Knowledge base (synthetic):**

- `data/setup_steps.json` - 8 setup steps with **device-specific instructions** for desktop browser, iOS app and Android app; supported browsers (Chrome/Edge 110+, Firefox 115+, Safari 16+) and OS minimums (iOS 15+, Android 10+). Loaded by `knowledge/checklist.py`, which computes progress and the next required step.
- `data/troubleshooting_guide.json` - **16 guide entries TG-01 ... TG-16** (camera, microphone, sound, echo, network, browser, app crash, visit code, waiting room, consent, video quality). Each entry has a title, symptom phrases, device list, related step and fix steps.

**Information retrieval with BM25** (`knowledge/retriever.py`): given the user's problem description, rank guide entries. BM25 (Okapi Best Matching 25) is the standard lexical ranking function used in search engines:

```
score(D, Q) = Σ over query terms t:  IDF(t) × f(t,D) × (k1 + 1) / ( f(t,D) + k1 × (1 − b + b × |D| / avgdl) )

IDF(t) = ln( 1 + (N − n(t) + 0.5) / (n(t) + 0.5) )
```
- `f(t,D)` term frequency in the entry; `|D|` entry length; `avgdl` average length; `N` number of entries; `n(t)` entries containing t.
- **IDF** rewards rare, informative words ("echo", "permission") over common ones.
- **k1 = 1.5** controls term-frequency saturation (the 5th "camera" adds little); **b = 0.75** normalises for long entries.

**Our domain adaptations:**

1. **Field boosting** - title and symptom phrases are repeated in the indexed text so they weigh more than fix-step text.
2. **Device filter** - only entries for the user's device are considered (an iPhone user never gets Android steps).
3. **Step boost (+2.0)** - if NLU found "camera", camera entries get a bonus (combines structured NLU output with lexical retrieval).
4. **Minimum score 1.0** - below it, "no match", so the assistant escalates instead of giving an irrelevant answer.
5. **Citations** - every answer shows the source, e.g. `[TG-03] "Camera permission denied on Android"` (grounded, verifiable answers).

**Troubleshooting loop and escalation:** show best entry -> ask "Did that fix it?" -> **yes**: tick the step; **no**: try the next-best entry (excluding ones already tried); after **2 failed attempts** or no match -> create a simulated support ticket `SUP-XXXXXX`.

*Why BM25 and not embeddings/LLM?* Small keyword-rich guide, deterministic, no model download, exact citations, no hallucination. Dense / hybrid retrieval is our Phase II comparison.

### 4.2 Live demo (web UI)

New session, then:

| Type this | What to point out |
|---|---|
| `Code TH-4821, I have an Android phone` | Device known -> Android filter active |
| `my camera is not working` | Top hit **TG-03** Android camera fix, cited |
| `yes that fixed it` | Camera step ticked automatically |
| `now the microphone is not detected` | **TG-06** (step boost for microphone) |
| `no` | Escalation -> ticket `SUP-XXXXXX` |

Second session for validation with retrieval: `TH-4821` -> `laptop with internet explorer` (incompatible browser, **TG-10**) -> `my speed is 0.6 mbps` (below 1.5 Mbps, **TG-09**).

Optionally show `data/troubleshooting_guide.json` (one entry) and the retrieval part of `python scripts/evaluate.py`.

### 4.3 What to say (script)

> "I am Duggina Mohitha, BITS ID 2025AB05269. My module is the knowledge base and troubleshooting retrieval. The checklist file gives device-specific steps; the troubleshooting guide has 16 synthetic entries. When the user describes a problem, I rank the entries with BM25, which combines term frequency, inverse document frequency and length normalisation. I added three domain improvements: a device filter, a boost for the component the NLU detected, and a minimum score so that we escalate instead of giving a wrong answer.
>
> Here the Android user says the camera is not working; the top result is TG-03, and the reply cites it. When the guide does not help, after the user says 'no' a simulated support ticket is raised. On 16 labelled queries the retriever reaches **Hit@1 = 1.0 and MRR = 1.0**."

### 4.4 Likely questions

| Question | Answer |
|---|---|
| BM25 vs TF-IDF? | BM25 adds term-frequency saturation (k1) and length normalisation (b), so it ranks better. |
| What are Hit@1 and MRR? | Hit@1 = correct entry ranked first; MRR = average of 1/rank of the correct entry. |
| What if no entry matches? | Score < 1.0 -> no hit -> escalation ticket; we never invent instructions. |
| Why cite sources? | Users and clinic staff can verify the advice; it is the basis of grounded RAG. |
| Limitation? | Lexical matching misses paraphrases without shared words; Phase II adds dense embeddings. |

<div class="pagebreak"></div>

## 5. Module 4 - Mock Services, Persistence, Interfaces, Testing & Evaluation (P Ramesh Yadav, ~4 min)

### 5.1 Theory

**Mock backend services** (`services/`) - the brief requires simulated, not real, actions:

- `visit_service.py`: synthetic visit schedule (`data/visits.json`) with times **relative to server start**, so the demo works at any time. Checks status (scheduled / cancelled), code format and the **join window** (15 min before to 30 min after start). A successful join returns a simulated waiting-room URL (`telehealth.example.invalid`) and queue position.
- `device_check.py`: **pre-flight check** before joining - browser/OS compatibility, speed >= 1.5 Mbps, camera and microphone ready. If a check fails, the step is re-opened and the user is guided to fix it.

**Persistence** (`storage/session_store.py`): **SQLite** with two tables -
`sessions(session_id, state_json, updated_at)` and `turns(id, session_id, role, text, intent, confidence, created_at)`.
Upsert on save, a thread lock for concurrent API requests, and a transcript per session for auditing and evaluation.

**Interfaces** (`interface/`): one `AssistantService` (load state -> `DialogueManager.handle` -> save state + log turns) shared by

- **FastAPI REST API**: `POST /sessions`, `POST /chat`, `GET /sessions/{id}`, `GET /sessions/{id}/transcript`, `DELETE /sessions/{id}`, `GET /health`. Pydantic validates requests (message > 2,000 chars -> HTTP 422; unknown session -> 404); a global handler hides stack traces.
- **Web UI** (HTML/CSS/JS) with a live status sidebar; **CLI** with `--debug`.

**Testing and evaluation:**

- **pytest - 64 tests**: unit tests per module, 5 scenario tests (UC1-UC5), edge tests (empty, gibberish, long input, cancelled/expired codes, old iOS, early join, urgent medical input, restart), API tests with FastAPI `TestClient`.
- **Fixed simulated clock** in tests -> reproducible results.
- **Metrics** (`scripts/evaluate.py`): task success rate, edge pass rate, average turns, latency p50/p95 (measured with `time.perf_counter()`), plus intent and retrieval metrics.

### 5.2 Live demo

1. **UC5 - actionable outcome (web UI):** new session -> `TH-4821, laptop, using Chrome` -> `join my visit` (**blocked**, open steps listed) -> `speed test 15 mbps` -> `the audio and video test worked` -> `I accepted the consent form` -> `yes` -> **pre-flight passed, waiting-room link, queue position 1**.
2. **Edge cases:** new session -> press Send on empty input -> `asdf qwer` -> `TH-6194` (cancelled) -> `TH-3307` (expired) -> `what dose of paracetamol should I take?` (declined) -> `I have chest pain` (emergency message).
3. **API:** open `/docs` (Swagger), run `POST /sessions`, then `POST /chat` with `{"session_id": "...", "message": "TH-4821 on Android"}`, then `GET /sessions/{id}/transcript`.
4. **Tests and metrics:** `python -m pytest` (64 passed) and `python scripts/evaluate.py`.

### 5.3 What to say (script)

> "I am P Ramesh Yadav, BITS ID 2025AA05964. My module is the backend, persistence, interfaces and testing. The visit service simulates the clinic schedule and join window; the pre-flight check verifies compatibility, speed, camera and microphone before joining. Here, joining is blocked until the required steps are done; after completing them, the pre-flight check passes and the user is placed in the simulated waiting room - this is the actionable outcome.
>
> Every turn is stored in SQLite, and the same service powers the REST API, the web UI and the CLI. Here is the Swagger page and the transcript endpoint. For negative cases: empty input, gibberish, cancelled and expired codes, and medical questions are all handled without crashing.
>
> Our test suite has **64 tests, all passing**. Task success is 100 % across 5 scenarios repeated 5 times, edge cases pass 4 out of 4, and median turn latency is below 1 millisecond on a CPU."

### 5.4 Likely questions

| Question | Answer |
|---|---|
| Why mock services? | The brief forbids real external actions and real patient data; mocks make the behaviour testable and safe. |
| Why SQLite? | Zero configuration, file-based, survives restarts, enough for Phase I; Redis/Postgres for scale later. |
| How do you make tests reproducible? | Fixed simulated clock, deterministic models, pinned dependency versions. |
| What does HTTP 422 mean? | Request validation failed (Pydantic), e.g. message too long. |
| How was latency measured? | `time.perf_counter()` around `DialogueManager.handle()` for 195 turns, batch size 1, single process, CPU. |

<div class="pagebreak"></div>

## 6. Conclusion (P Ramesh Yadav, ~1 min)

> "To summarise: we built a task-oriented telehealth setup assistant that carries context across turns, asks for missing information, validates and corrects user input, troubleshoots with cited sources, escalates when needed, and joins a simulated visit.
>
> | Metric | Result |
> |---|---|
> | Task success (5 use cases x 5 runs) | 100 % |
> | Edge cases | 4 / 4 |
> | Intent accuracy / macro-F1 | 84.8 % / 0.884 |
> | Retrieval Hit@1 / MRR | 1.0 / 1.0 |
> | Average turns | 5.4 |
> | Tests | 64 passed |
>
> Limitations: the intent model is trained on a small synthetic set, entity extraction is rule-based, and device checks are simulated. In Phase II we plan a transformer-based NLU, hybrid dense + BM25 retrieval, real browser camera/microphone checks, a voice channel and a small user study.
>
> We used an AI coding assistant to help scaffold code and documentation; all output was reviewed and tested by us, and each member can explain their module. Thank you."

## 7. Quick glossary (for viva)

| Term | Meaning |
|---|---|
| Intent | The user's goal in one message (e.g. `report_problem`). |
| Entity / slot | A detail needed by the task (visit code, device). |
| DST | Dialogue State Tracking - keeping the conversation memory up to date. |
| Policy | Rule/model that picks the next system action from the state. |
| NLG | Natural Language Generation - producing the reply text (templates here). |
| Fallback | Safe reply when input is not understood. |
| BM25 | Lexical ranking function using TF, IDF and length normalisation. |
| Grounding / citation | Answer comes from a known source and names it. |
| Hit@k, MRR | Retrieval metrics: correct item in top-k; mean of 1/rank. |
| Macro-F1 | Average F1 across classes, each class weighted equally. |
| p50 / p95 latency | Median and 95th-percentile response time. |

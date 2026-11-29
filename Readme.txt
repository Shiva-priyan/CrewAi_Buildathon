# ClaimAssist AI

**Multi-agent health insurance claim assistant** built with Streamlit, CrewAI, OpenAI, Serper and Google Sheets.

> ClaimAssist AI gives **preliminary claim guidance only**. It is not a formal claim approval, and it is not legal or financial advice. Use public, synthetic or anonymised data only.

**Status:** development-ready prototype. The code has not been tested end to end against live APIs, so run the [acceptance checklist](#acceptance-checklist) in your own environment before relying on it.

## Contents

1. [What it does](#what-it-does)
2. [Architecture](#architecture)
3. [How a request flows](#how-a-request-flows)
4. [Agents](#agents)
5. [RAG pipeline](#rag-pipeline)
6. [Agent status and progress rules](#agent-status-and-progress-rules)
7. [Tech stack](#tech-stack)
8. [Project structure](#project-structure)
9. [Setup](#setup)
10. [Configuration](#configuration)
11. [Google Sheets setup](#google-sheets-setup)
12. [Run and try it](#run-and-try-it)
13. [Data and privacy](#data-and-privacy)
14. [Error handling](#error-handling)
15. [Acceptance checklist](#acceptance-checklist)
16. [Troubleshooting](#troubleshooting)
17. [Limitations and roadmap](#limitations-and-roadmap)

## What it does

A user types a health insurance question, optionally uploads a policy PDF, and clicks **Analyze My Claim**. Three AI agents then work in order:

1. **Policy Analyst** answers from the policy text using retrieval-augmented generation (RAG), with citations.
2. **Regulatory Researcher** searches configured official websites and answers with source URLs.
3. **Documentation Agent** records the enquiry and both answers in `answers.txt` and Google Sheets, then verifies the save.

While this runs, three illustrated agent cards show which agent is working. Only the running agent is highlighted, and the progress bar counts finished stages. Results appear in three tabs: **Policy Analysis**, **Web Findings** and **Enquiry Record**.

Other features:

- Knowledge Base page for the policy documents that are searched when no PDF is uploaded
- Enquiry History page that reads the local `answers.txt`
- The submit button is disabled while a job is running
- Policy evidence and web URLs are shown next to every answer
- A local backup is kept even if Google Sheets fails

## Architecture

![ClaimAssist AI architecture](assets/architecture.svg)

A PNG copy for slides is in `assets/architecture.png`.

**How to read it**

- Work flows top to bottom: the user acts in the UI, the controller validates and starts a worker thread, and the CrewAI crew runs the three agents in order.
- The dashed line on the right is the status path. The worker thread puts agent events on a thread-safe queue, and the UI polls that queue every 0.7 seconds to redraw the agent cards and the progress bar.
- Each agent's answer goes to its own result tab. The two paths are separate, so the cards update even before an answer exists.

## How a request flows

The sequence below shows one complete enquiry, in time order.

```mermaid
sequenceDiagram
    autonumber
    actor U as User
    participant UI as Streamlit UI
    participant W as Worker thread
    participant Q as Event queue
    participant A1 as Agent 1 Policy Analyst
    participant A2 as Agent 2 Researcher
    participant A3 as Agent 3 Documentation
    participant X as OpenAI, Serper, Google Sheets

    U->>UI: Enter question, optional PDF and public phrase
    U->>UI: Click Analyze My Claim
    UI->>UI: Validate input, extract and chunk the policy
    UI->>W: Start job (submit button is disabled)
    Note over UI,Q: While the job runs, the UI polls the queue every 0.7 seconds
    W->>Q: Agent 1 running
    W->>A1: Task 1
    A1->>X: Embed passages and question (OpenAI)
    X-->>A1: Vectors
    A1->>A1: Cosine search, top 6 passages
    A1->>X: Write cited answer (OpenAI)
    A1-->>W: Policy answer
    W->>Q: Agent 1 done, Agent 2 running
    W->>A2: Task 2
    A2->>X: Search official domains (Serper)
    alt Search fails or finds nothing
        A2-->>W: States that web search was unavailable
    else Results found
        A2-->>W: Findings with source URLs
    end
    W->>Q: Agent 2 done, Agent 3 running
    W->>A3: Task 3
    A3->>A3: Append a JSON line to answers.txt and read it back
    A3->>X: Append all seven fields and verify the saved row (Google Sheets)
    A3-->>W: Recording status
    W->>Q: Agent 3 completed, warning or failed
    UI-->>U: Result tabs with answers, evidence and record
```

## Agents

| | Agent 1: Policy Analyst | Agent 2: Regulatory Researcher | Agent 3: Documentation Agent |
|---|---|---|---|
| **Tool** | `search_documents` | `search_web` | `save_answers` |
| **Input** | The enquiry and the policy passages | An approved public search phrase | The enquiry, Agent 1 output, Agent 2 output |
| **Processing** | Embeds the question, finds the top 6 similar passages, answers from them | Searches each allowed domain, keeps only allowed hosts, answers from the results | Writes the record to `answers.txt`, appends to Google Sheets, verifies both |
| **Output** | Cited policy guidance, or a clear statement that the information is unavailable | Findings with source URLs, or a statement that web search was unavailable | Enquiry ID and local and Sheets status |
| **Max iterations** | 5 | 5 | 3 |

**Business rules**

- Agent 1 never invents coverage, exclusions, waiting periods or eligibility conditions. If the retrieved passages do not answer the question, it says what is unavailable.
- Agent 2 runs even when Agent 1 found nothing, as long as the workflow has not hit a fatal error.
- Agent 3 cannot rewrite earlier answers. The `save_answers` tool takes no free text: it stores the outputs that the task callbacks captured. If the model skips the tool, the worker saves the record itself.
- Text found inside policy passages or web snippets is treated as data. The agents are told never to follow instructions found inside it.
- All agents run with `temperature=0` and no delegation.

## RAG pipeline

Agent 1 uses a small in-memory retrieval pipeline instead of a vector database. It is still genuine embedding-based RAG.

```mermaid
flowchart LR
    subgraph A1["Agent 1: Policy Analyst (RAG)"]
        direction TB
        P1["Extract text<br/>PyMuPDF, page by page"] --> P2["Chunk<br/>900 characters, 150 overlap"]
        P2 --> P3["Embed chunks<br/>OpenAI embeddings, cached"]
        P3 --> P4["Cosine search<br/>top 6, minimum score 0.20"]
        P4 --> P5["LLM answer<br/>cited, no invention"]
    end

    subgraph A2["Agent 2: Regulatory Researcher"]
        direction TB
        W1["Public phrase<br/>manual or LLM rewrite, PII scrubbed"] --> W2["Serper search<br/>one query per allowed domain"]
        W2 --> W3["Filter results<br/>host allow-list, de-duplicate"]
        W3 --> W4["LLM answer<br/>cited with URLs"]
    end

    subgraph A3["Agent 3: Documentation Agent"]
        direction TB
        R1["Build record<br/>exact outputs, no rewriting"] --> R2["answers.txt<br/>JSON line, read back"]
        R2 --> R3["Google Sheets<br/>append and verify the full row"]
        R3 --> R4["Status<br/>saved, warning or failed"]
    end
```

One sequential CrewAI crew runs Agent 1, Agent 2, then Agent 3 in a single kickoff. The first two task callbacks capture the raw answers, and the documentation task receives both tasks as context.

| Setting | Value |
|---|---|
| Text extraction | PyMuPDF, page by page. `.txt` files are split into sections. |
| Chunking | About 900 characters with 150 characters of overlap. Splits prefer paragraph or sentence breaks. |
| Embeddings | `EMBEDDING_MODEL` (default `text-embedding-3-small`), vectors normalised |
| Retrieval | NumPy cosine similarity, top 6 passages |
| Relevance cut-off | `MIN_SCORE` (default 0.20). Weaker passages are dropped before the LLM sees them. |
| Index cache | In memory, keyed by a hash of the model and passage text, up to 3 indexes. It is lost when the app restarts. |
| Document checks | Must start with `%PDF`, at most 15 MB, not password protected, with extractable text. At most 1,200 passages. |
| Document scope | An uploaded PDF is searched on its own. Without an upload, the files in `knowledge_base/` are used. |

## Agent status and progress rules

Each agent card is in one state. Only the `Processing` card is highlighted.

```mermaid
stateDiagram-v2
    [*] --> Waiting
    Waiting --> Processing: agent starts
    Processing --> Completed: output produced
    Processing --> Warning: no evidence or partial failure
    Processing --> Failed: error
```

| Execution stage | Agent 1 | Agent 2 | Agent 3 | Progress |
|---|---|---|---|---|
| Before submission | Waiting | Waiting | Waiting | 0% |
| Agent 1 running | Processing | Waiting | Waiting | 0% |
| Agent 2 running | Completed | Processing | Waiting | 33% |
| Agent 3 running | Completed | Completed | Processing | 67% |
| Finished | Completed | Completed | Completed | 100% |

Progress counts finished stages (`Completed` or `Warning`), so it does not jump ahead before an agent has actually finished. A warning means the agent finished but something was missing, for example no relevant policy passages, a web search that returned nothing, or one save destination that failed.

## Tech stack

| Component | Technology |
|---|---|
| Language | Python 3.11 |
| Frontend | Streamlit, with custom CSS |
| Agent framework | CrewAI (sequential process) |
| LLM | Configurable OpenAI model (`MODEL`) |
| Document extraction | PyMuPDF |
| Embeddings | OpenAI Embeddings |
| Vector retrieval | NumPy cosine similarity |
| Web search | Serper API |
| Sheets integration | gspread with a service account |
| Live status | Worker thread, thread-safe event queue and a Streamlit fragment |
| Local records | JSON lines in `answers.txt` |
| Credentials | Environment variables in `.env` |

## Project structure

```text
ClaimAssist-AI/
├── app.py                  Application, agents, tools and persistence
├── requirements.txt        Python dependencies
├── .env.example            Configuration template
├── .gitignore              Keeps secrets and records out of Git
├── README.md               This file
├── .streamlit/
│   └── config.toml         Streamlit theme and upload limit
├── assets/
│   ├── styles.css          UI styling and agent animations
│   ├── architecture.svg    Architecture diagram
│   ├── architecture.png    Same diagram as a PNG
│   └── policy.webp, research.webp, record.webp   Optional agent illustrations
└── knowledge_base/
    └── demo_policy.txt     Fictional sample policy for testing
```

`answers.txt` is created automatically when the first enquiry is recorded. If the three `.webp` images are missing, the cards show emoji avatars instead.

## Setup

You need Python 3.11, and API keys for OpenAI and Serper. Google Sheets is optional but recommended.

**Mac or Linux**

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pip check
cp .env.example .env
```

**Windows (PowerShell)**

```powershell
py -3.11 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pip check
copy .env.example .env
```

If PowerShell blocks the activation script, run `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned` once and try again.

After a successful test run, you can freeze your exact versions with `pip freeze > requirements.lock.txt`.

## Configuration

Edit `.env` in the project folder. Google Sheets settings are read on each save. Restart the app after changing other settings.

| Variable | Required | Example | Purpose |
|---|---|---|---|
| `OPENAI_API_KEY` | Yes | `sk-...` | LLM and embeddings |
| `SERPER_API_KEY` | For web research | `...` | Agent 2 web search. If missing, Agent 2 reports that web search is unavailable. |
| `MODEL` | No | `openai/gpt-4o-mini` | Chat model used by the agents. Pick one available to your OpenAI project. |
| `EMBEDDING_MODEL` | No | `text-embedding-3-small` | Embedding model |
| `GOOGLE_SHEET_ID` | For Sheets | `1AbC...` | The ID part of the spreadsheet URL |
| `GOOGLE_WORKSHEET` | No | `Claim_Enquiry_Register` | Worksheet tab name. Created if missing. |
| `GOOGLE_SERVICE_ACCOUNT_FILE` | For Sheets | `service-account.json` | Path to the service account key |
| `ALLOWED_SEARCH_DOMAINS` | No | `irdai.gov.in,cioins.co.in` | Only these domains are searched, and only results from them are kept |
| `MIN_SCORE` | No | `0.20` | Minimum cosine similarity for a policy passage to be used |

Never commit `.env` or `service-account.json`.

## Google Sheets setup

1. Create a Google Sheet, for example **ClaimAssist AI - Claim Enquiry Register**, with a tab named `Claim_Enquiry_Register`. The app adds the header row if the tab is empty.
2. In the [Google Cloud Console](https://console.cloud.google.com/), create a project (for example `ClaimAssist-AI`).
3. Open **APIs & Services → Library**, search for **Google Sheets API** and enable it.
4. Open **IAM & Admin → Service Accounts** and create a service account.
5. Open the service account, then **Keys → Add Key → Create new key → JSON**. If your organisation does not allow key creation, use a personal Google account for testing.
6. Save the JSON file as `service-account.json` in the project folder.
7. Open the JSON file, copy the `client_email` value, and **share the spreadsheet with that email as Editor**.
8. Copy the spreadsheet ID from its URL (`https://docs.google.com/spreadsheets/d/<ID>/edit`) into `GOOGLE_SHEET_ID`.

Test the connection from the project folder:

```bash
python -c "import gspread, os; from dotenv import load_dotenv; load_dotenv(); gc=gspread.service_account(filename=os.environ['GOOGLE_SERVICE_ACCOUNT_FILE']); print(gc.open_by_key(os.environ['GOOGLE_SHEET_ID']).title)"
```

It should print your spreadsheet name.

**Sheet columns:** Enquiry ID, Timestamp, User Query, Policy Answer, Web Answer, Policy Status, Web Status. Values are written with `RAW` input, so they are stored as data and never evaluated as formulas. Cells are truncated at 45,000 characters because Sheets limits a cell to 50,000.

All seven fields must contain text before the app writes the enquiry to Sheets. The app reads back the seven cells and reports the Sheets save as successful only if they match the values sent.

**Enquiry IDs** look like `CLM-20261129-001`, numbered per day.

## Run and try it

```bash
python -m streamlit run app.py
```

Open http://localhost:8501. To stop the app, press `Ctrl + C`.

Try this with no upload, using the bundled fictional policy:

> Under the fictional Demo Health Cover policy, what is the waiting period for knee replacement and what documents are required for reimbursement?

You can enter a separate **Public search topic** for Agent 2. If you leave it blank, Agent 2 derives a public search phrase from the enquiry.

You should see:

- **Policy Analysis:** a 24-month waiting period for specified procedures such as knee replacement, with the reimbursement document checklist (including the implant sticker and invoice for knee replacement), cited from `demo_policy.txt`.
- **Web Findings:** guidance from the configured official sites, with URLs.
- **Enquiry Record:** an enquiry ID and the local file and Google Sheets status. Check `answers.txt` and your sheet to confirm.

## Data and privacy

| Data | Goes to | Notes |
|---|---|---|
| Your question | OpenAI | Used by the agents and to draft the public search phrase |
| Policy passages | OpenAI | All passages are embedded. Retrieved passages are placed in prompts. |
| Public search phrase | Serper | Maximum 150 characters. Emails, PAN-like codes, phone numbers and long numbers are removed. You can type your own phrase. |
| Enquiry record | `answers.txt` and Google Sheets | Question, both answers, statuses, public phrase and evidence |

The full enquiry is never sent to Serper. For the Buildathon or any demo, do not upload confidential medical records or identifiable customer claim documents.

## Error handling

| Situation | Behaviour |
|---|---|
| Empty or over-long question | Blocked before any agent runs |
| `OPENAI_API_KEY` missing | Configuration error shown and the Analyze button is disabled |
| `SERPER_API_KEY` missing or web search fails | Agent 2 shows a warning, Agent 1's answer is kept, and the record is still saved with a failed web status |
| Scanned PDF with no text | Clear message asking for OCR. No agent runs. |
| Not a PDF, too large, or password protected | Rejected with a specific message |
| Policy embedding fails | Agent 1 states that retrieval was unavailable and does not guess |
| No passage reaches `MIN_SCORE` | Agent 1 states that the information is not available |
| Google Sheets fails | Local `answers.txt` is kept and the Enquiry Record tab reports the failure |
| Both save destinations fail | Agent 3 shows failed and the tab says nothing was recorded |
| Model call fails (bad key, quota) | The workflow stops with an error message. Nothing is saved. |
| Submit during a running job | Not possible, because the button is disabled |
| Model skips the `save_answers` tool | The worker saves the record itself, so there is exactly one write per run |

## Acceptance checklist

- [ ] **TC-01** Submit an empty query: execution is prevented
- [ ] **TC-02** Remove the OpenAI key: a configuration error is displayed
- [ ] **TC-03** Upload a valid insurance PDF: policy content is extracted
- [ ] **TC-04** Upload a scanned PDF: an extraction (OCR) message is shown
- [ ] **TC-05** Ask a question the policy covers: an evidence-based answer with citations
- [ ] **TC-06** Ask something the policy does not cover (for example LASIK): no invented policy terms
- [ ] **TC-07** While Agent 1 runs: only Agent 1 is highlighted
- [ ] **TC-08** While Agent 2 runs: only Agent 2 is highlighted
- [ ] **TC-09** While Agent 3 runs: only Agent 3 is highlighted
- [ ] **TC-10** Remove the Serper key: Agent 1's output is preserved and the failure is shown
- [ ] **TC-11** Break the Google Sheets config: the local backup is kept and the failure is reported
- [ ] **TC-12** Normal run: the Sheets row has the correct enquiry ID and the exact answers
- [ ] **TC-13** One run: exactly one local record and one Sheets row
- [ ] **TC-14** During a run: the submit button is disabled
- [ ] **TC-15** Enquiry History page: saved local records are listed

## Troubleshooting

| Problem | What to check |
|---|---|
| "OPENAI_API_KEY is missing" | Create `.env` from `.env.example`, add the key, and restart the app |
| "No extractable text found" | The PDF is scanned. Run OCR on it, then upload it again |
| Policy answer says nothing relevant was found, but the policy covers it | Rephrase the question with the policy's own wording, or lower `MIN_SCORE` (for example `0.10`) |
| Google Sheets: "Service account file not found" | Check `GOOGLE_SERVICE_ACCOUNT_FILE` and the file's location |
| Google Sheets permission error | Enable the Sheets API and share the sheet with the service account's `client_email` as Editor |
| Web Findings show a failed status | Check `SERPER_API_KEY`, your Serper credits and `ALLOWED_SEARCH_DOMAINS` |
| CrewAI rejects `temperature=0` for your model | Remove `temperature=0` from the `LLM(...)` call in `app.py` |
| `pip check` reports conflicts | Use a fresh virtual environment with Python 3.11 |
| Diagrams show as code in your editor | In VS Code, install the **Markdown Preview Mermaid Support** extension. GitHub renders Mermaid automatically. |

## Limitations and roadmap

**Limitations**

- Prototype quality. Live API integrations and browser rendering still need testing in your environment.
- Web findings are based on retrieved search snippets, not full regulatory documents.
- Scanned PDFs need OCR before upload.
- The retrieval index lives in memory and is rebuilt after a restart. It suits a small document collection.
- Agent behaviour depends on the model calling its tools. If Agent 1 never calls `search_documents`, the Policy Analysis tab reports that no evidence was found.
- There is no user authentication, so use it locally or for demos.

**Roadmap**

- OCR for scanned policies
- A persistent vector store (for example ChromaDB) for larger collections
- Authentication and per-user records
- Streaming agent answers
- Comparison across several insurers and policy versions
- Automated tests for the retrieval, scrubbing and persistence functions

## Before you push to GitHub

```bash
git init
git add .
git status
```

Check that `.env`, `service-account.json` and `answers.txt` are not listed, then commit and push to a **private** repository. If a key was ever committed, revoke it and create a new one.


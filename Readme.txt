# **ClaimAssist AI — Complete System Architecture**

### **Multi-Agent Health Insurance Claim Assistance Platform**

Based on your updated README, ClaimAssist AI is a **Python-based, multi-agent intelligent application that combines document intelligence (RAG), live web research and automated data recording** to assist health insurance policyholders.

The application has three specialized AI agents, managed by CrewAI, with a lightweight Streamlit frontend that allows users to visually monitor the execution of each agent.

Your architecture is relatively simple but incorporates several important modern AI concepts, including LLMs, RAG, embeddings, vector similarity, agent orchestration, asynchronous processing, API integration and verified data persistence.

## **1. Project at a glance**

# **3**

Specialized AI agents

# **2**

AI models — LLM and Embeddings

# **3**

External API integrations

# **2**

Data storage destinations

# **0.7 sec**

UI status polling interval

# **15 MB**

PDF upload limit

## **2. Complete technical architecture diagram**

Execution and data flow

Live status event flow

### **Architecture in layman's terms**

Imagine that ClaimAssist AI is a small health insurance office with three employees.

- The first employee reads the insurance policy and explains its conditions.
- The second employee checks government and regulatory websites for additional information.
- The third employee enters the question and both answers into a register.

CrewAI acts as the office manager, assigning the work in the correct sequence. OpenAI provides intelligence to the employees. Streamlit acts as the customer service counter where the user submits questions and receives answers.

## **3. Complete technology stack**

| Architecture layer    | Technology used             | Explanation in simple terms                         |
| --------------------- | --------------------------- | --------------------------------------------------- |
| Frontend              | Streamlit                   | Creates the application screen                      |
| UI styling            | HTML and CSS                | Controls colors, fonts, cards and animations        |
| Backend               | Python 3.13                 | Executes the application logic                      |
| AI framework          | CrewAI                      | Manages the three AI agents                         |
| Large Language Model  | GPT-4o mini                 | Understands questions and generates answers         |
| Embedding model       | text-embedding-3-small      | Converts text into numerical representations        |
| Document processing   | PyMuPDF                     | Reads insurance PDF documents                       |
| Knowledge retrieval   | RAG                         | Finds relevant information in policy documents      |
| Vector computation    | NumPy                       | Compares the question with policy passages          |
| Web search            | Serper API                  | Searches the internet                               |
| Agent execution       | Process.sequential          | Executes agents one after another                   |
| Background processing | Python Threading            | Runs tasks without blocking the interface           |
| Event communication   | Python Queue                | Transfers agent status updates to the UI            |
| Local storage         | JSON Lines / TXT            | Saves enquiries on the local computer               |
| Cloud storage         | Google Sheets               | Maintains an online enquiry register                |
| Sheets integration    | Google Sheets API / gspread | Writes and verifies spreadsheet records             |
| Authentication        | Google Service Account      | Gives the application authorized spreadsheet access |
| Configuration         | Environment variables       | Stores keys and application settings                |
| Dependency management | pip / requirements.txt      | Installs required Python libraries                  |
| Environment isolation | Python venv                 | Maintains project-specific dependencies             |
| Source control        | Git                         | Tracks source code changes                          |
| Application hosting   | Local Streamlit server      | Runs the application in the browser                 |

**Important:** The updated architecture does not require React, FastAPI, MySQL, ChromaDB, Pinecone, FAISS or a separate backend server. The frontend and backend logic operate within the Python-based Streamlit application.

# **4. Frontend architecture**

## **Streamlit**

Application presentation layer

Streamlit converts Python instructions into an interactive web application. It eliminates the need to develop a separate frontend using JavaScript frameworks.

The frontend is responsible for everything the user sees and interacts with.

## **Frontend components**

# **ClaimAssist AI**

Health Insurance Claim Assistant

What is the waiting period for knee replacement under my health insurance policy?

Upload PDF — UI reference

&#x20;Analyze My Claim

**AI Agent Workflow**

[Bijak Web](https://images.openai.com/static-rsc-4/HyH-m_SSpLeWy1LvTkr-X2gAx1rQyPd4w074ZVbpRa28gqsje--9ogIhb4fCllUOkTTjXOl-l46iBALX5OTfyF3AmTE2y5Ch40HuDv3r666YZ1Pm5J6DAy7MtqSvxJOIvBvzprU8uB2WMYQQIlus_7R5Nfw3XfS-jkjife2r-pI?purpose=inline)

Policy Analyst

Waiting

[Can I Find a Remote Nursing Job in the US and Live Overseas?](https://images.openai.com/static-rsc-4/JAPDJjNOiW1GdE00wP6iB1P-l9oVbuSLgqfH9mbDJjHIMfalUcZI1M9tNfTDGMQRdxJvCqEW-mohGn4X5T0WSB5k9DR-JXSJcImba6u-j-uaVe1NAEojW0ch4II0OIRmCOpbglcqoeFbEiRj7kANS0Ah-7GwpSTOn_kPhEjG2as?purpose=inline)

Regulatory Researcher

Waiting

[AI Female Manager Avatar Images - Royalty-Free AI Visuals & Art | IconScout](https://images.openai.com/static-rsc-4/r-RTJeixNSlj7cVGrOO6F0lALA3mq5otkOAPLliSkXM-QUHnPsJRmRTjpHWuzA7C6mv1NxKmTSPGt5ogszy7gtNX8Yca4mbO2V2-tgizCLpqHpyMSy1htsqsRv-MRcl_m3xhTpX27a_pjaugjDkTx-Y73SAitxT40RoVV6SKzPw?purpose=inline)

Documentation Agent

Waiting

Overall progress

**0%**

Policy AnalysisWeb FindingsEnquiry Record

Waiting for user enquiry

Interactive illustration of the workflow, not a live execution of your local application.

| Frontend component  | Responsibility                                    |
| ------------------- | ------------------------------------------------- |
| User query box      | Accept insurance-related questions                |
| PDF uploader        | Accept policy documents up to 15 MB               |
| Analyze My Claim    | Trigger the AI workflow                           |
| Agent illustrations | Represent the responsibilities of each agent      |
| Agent status        | Display Waiting, Processing, Completed or Warning |
| Progress bar        | Display completed processing stages               |
| Policy Analysis tab | Display Agent 1 response                          |
| Web Findings tab    | Display Agent 2 response                          |
| Enquiry Record tab  | Display Agent 3 recording confirmation            |

HTML and CSS control the visual presentation, whereas Python and Streamlit control the behavior of the application.

# **5. Backend architecture**

The backend is the part of the application that the user does not directly see. It performs document processing, communicates with AI models, calls external services, manages execution and saves the results.

## **Python 3.13**

Core backend programming language

**Input validation**Checks query and uploaded document

**Document processing**Extracts and prepares policy information

**AI orchestration**Creates agents and assigns their tasks

**API communication**Connects OpenAI, Serper and Google Sheets

**Execution management**Controls background processing and agent events

**Persistence**Records and verifies enquiry data

### **Is Streamlit frontend or backend?**

In your project, Streamlit is primarily the web application framework, while Python provides the backend logic.

In a traditional enterprise application, the architecture might consist of a separate React frontend, Java backend and MySQL database.

In ClaimAssist AI, the architecture is simpler:

**Traditional application**

React / Angular

REST API

Java / Python backend

Database

**ClaimAssist AI**

**Streamlit**

Web interface

**Python + CrewAI**

Backend and intelligence

**TXT + Google Sheets**

Storage

This makes your project easier to develop, maintain and demonstrate without additional infrastructure.

# **6. AI orchestration architecture — CrewAI**

CrewAI is the framework that coordinates your three AI agents.

It is important to understand that **CrewAI itself is not the AI model**. It is responsible for managing the agents that use the AI model.

## **Fundamental components**

| Component | Simple explanation             | In ClaimAssist AI                |
| --------- | ------------------------------ | -------------------------------- |
| Agent     | Who performs the work?         | Policy Analyst                   |
| Role      | What kind of employee is it?   | Insurance policy specialist      |
| Goal      | What should it achieve?        | Answer using policy information  |
| Task      | What work is assigned?         | Analyze the user's enquiry       |
| Tool      | What resource can it use?      | RAG document retrieval           |
| LLM       | What provides intelligence?    | GPT-4o mini                      |
| Crew      | Who coordinates the employees? | CrewAI                           |
| Process   | In what order do they work?    | Sequential                       |
| Callback  | How is completion reported?    | Capture output and update status |

**CrewAI**

Manager of the AI workforce

**Agent 1**

Policy Analyst

RAG

**Agent 2**

Researcher

Serper

**Agent 3**

Documentation

Save tool

**OpenAI GPT-4o mini**

Shared reasoning and language-generation capability

All three agents use the configured LLM but have different instructions, tools and responsibilities.

You are not training three separate AI models. You are creating three specialized AI workers using a common underlying model.

# **7. Agent 1 — Policy Analyst architecture**

[3D illustration of Female Doctor Juliet holds blue clipboard with blank document.Health insurance. Professional therapist, hospital assistant.Medical presentation clip art isolated on blue background.](https://images.openai.com/static-rsc-4/yiFsFAMOLWTUDBWCfn0Br-GseQFb1lmeRM5igY1qLYP9qJLG17ikcrSKQAvXGWcjiWV2XsVWz0mEoXXa7q8dNarXM2ufUB_ba9Gi2OGu9rYTC7P4LBB1uWDuUy3eL7Dr-OUDFZGKQ9wf_RurDkxC33iv6cafaKwvpJNpSbtUOC9fVrnC-rxsgIuBXNb72m8i?purpose=inline)

## **Policy Analyst**

Document Intelligence Agent

Tool: search_documentsTechnology: RAG, PyMuPDF, OpenAI Embeddings and NumPy

The responsibility of Agent 1 is to understand insurance policy conditions and provide answers supported by the actual policy wording.

## **What happens internally?**

### **Stage A — Prepare the knowledge**

**Insurance policy document**Uploaded PDF or bundled fictional policy

**PyMuPDF**Extracts readable text from PDF pages

**Chunking**Splits large documents into smaller passages

**OpenAI Embedding Model**Converts passages into numerical vectors

**Embedding index**Stores vectors with document references

### **Stage B — Find and generate the answer**

**User query**What is the waiting period for knee replacement?

**Query embedding**Converts the question into a vector

**NumPy cosine similarity**Compares question and document vectors

**Relevant passages**Selects up to six candidate passages and filters weak matches

**GPT-4o mini**Understands the retrieved evidence and prepares the answer

**Policy Analysis**Answer with document and location references

## **7.1 What is RAG?**

RAG stands for **Retrieval-Augmented Generation**.

Consider an employee who is asked a question about an insurance policy. Instead of answering from memory, the employee opens the relevant policy document, finds the applicable clause and then explains the answer.

That is essentially what RAG does.

**Without RAG**

User question

LLM knowledge

General answer

May not know the actual insurance policy terms.

**With RAG**

User question

Retrieve policy clauses

LLM + Policy evidence

Grounded answer

Uses relevant clauses from the selected document.

RAG does not guarantee that an answer is correct, but it gives the model relevant source material and makes the resulting answer easier to verify.

## **7.2 What is chunking?**

Suppose an insurance policy contains 100 pages covering hospitalization, waiting periods, exclusions, claim submission and other conditions.

The application divides the document into smaller searchable passages called chunks.

**Health insurance policy**

Illustrative document contents

1

2

3

4

5

Chunk 1

Hospitalization coverage

Chunk 2

Waiting period conditions

Chunk 3

Reimbursement documents

Chunk 4

Policy exclusions

Chunk 5

Premium and renewal

Instead of sending the entire document to the AI model for every question, the application retrieves the most relevant passages.

## **7.3 What are embeddings?**

Computers work with numbers. An embedding model converts the meaning of text into a list of numbers called a vector.

For example:

Knee replacement waiting period

0.82

0.64

0.91

0.22

0.12

0.45

Waiting period for orthopedic surgery

0.79

0.68

0.87

0.25

0.15

0.43

Premium payment methods

0.15

0.24

0.12

0.86

0.91

0.65

Simplified illustrative vectors, not actual OpenAI embedding values.

The first two sentences have similar meanings even though their words are different. Their vector representations can therefore be similar.

Your application uses the OpenAI model:

`text-embedding-3-small`

Its purpose is to represent meaning numerically rather than to generate conversational answers.

## **7.4 What is cosine similarity?**

Cosine similarity measures how closely two vectors point in the same direction. Your application uses this technique to identify relevant policy passages.

\\(\mathbf a\cdot\mathbf b=a_xb_x+a_yb_y=\lVert\mathbf a\rVert\lVert\mathbf b\rVert\cos\theta\\)

\\(4(-1)+1(3)=-1\\)

Obtuse angle: negative

Inputs

x, yr, θ

\\(a_x\\)

\\(a_y\\)

\\(b_x\\)

\\(b_y\\)

Drag vector a or b

-6-4-2246-6-4-224xyab

Give feedback

NumPy performs the numerical comparison between the embedded user question and embedded policy passages.

For normalized vectors, their dot product gives the cosine similarity.

Your application uses two configurable parameters:

- `TOP_K = 6` — Retrieve up to six candidate passages.
- `MIN_SCORE = 0.20` — Discard passages below the configured similarity threshold.

**Interactive policy retrieval demonstration**

Question: What are the conditions for knee replacement?

Minimum similarity score

## **0.20**

Knee replacement waiting period

0.94

Hospitalization coverage

0.86

Specific treatment exclusions

0.72

Reimbursement documentation

0.61

Premium renewal

0.18

Policy cancellation

0.09

Passages selected for the LLM

## **4 / 6**

Scores are illustrative. A similarity score is a retrieval measure, not the probability that an insurance claim is eligible.

## **7.5 Is a vector database used?**

Your updated README describes an **embedding index with NumPy-based retrieval**, not a dedicated vector database.

| Parameter                 | Current implementation |
| ------------------------- | ---------------------- |
| Vector generation         | OpenAI Embeddings      |
| Vector comparison         | NumPy                  |
| Knowledge source          | PDF and text documents |
| Retrieval algorithm       | Cosine similarity      |
| Dedicated vector database | Not used               |

This is appropriate for a small prototype. Larger document collections could eventually use a specialized vector database, but it is not required for your current project.

# **8. Agent 2 — Regulatory Researcher architecture**

[TDM – KI-gestützter Kundenservice & Contact Center](https://images.openai.com/static-rsc-4/MJX9TIChls7riRGXxm3nELo_zDbMnLIF__OOtmAzLdc0E7C6Nf6J3drykVA2gMGiu8AvE6IRGasvLNHBt0vmU2QV1LTxI-AUlsfs5tkGT7QvMJ5oXSWrhkAkpa8sKFXtaEDJcyV86Tr9wK-VLY7ejYVJVSg_FrbQ0jHfwNl6N6U?purpose=inline)

## **Regulatory Researcher**

Live Web Intelligence Agent

Tool: search_webTechnology: Serper API and GPT-4o mini

Agent 1 has access to insurance policy documents. Agent 2 supplements that information by researching public insurance guidelines and claim procedures.

## **Agent 2 data flow**

**Original insurance enquiry**User asks about an insurance claim

**Public search topic preparation**Uses a separate topic or derives one from the enquiry

**Identifier scrubbing**Removes common personal identifier patterns

**Serper API**Searches the configured public domains

**Official search results**Website titles, snippets and URLs

**GPT-4o mini**Generates a response using retrieved information

**Web Findings**Regulatory guidance with source URLs

## **8.1 What is Serper API?**

Serper is an external search service that allows your Python application to retrieve Google search results programmatically.

Normally, a person opens Google, enters a question and reads search results manually.

Serper enables Agent 2 to perform that search through an API request.

Example public search phrase

**Health insurance reimbursement claim documents India**

**Serper Search API**

[image](https://www.google.com/s2/favicons?domain=https://irdai.gov.in\&sz=32)

**IRDAI**

Insurance regulator

[irdai.gov.in](https://irdai.gov.in/?utm_source=chatgpt.com)

[image](https://www.google.com/s2/favicons?domain=https://cioins.co.in\&sz=32)

**CIO**

Insurance Ombudsman information

[cioins.co.in](https://cioins.co.in/?utm_source=chatgpt.com)

**Agent 2 prepares findings**

Answer supported by retrieved search results

Your README defines these two approved domains by default. Additional domains can be configured through:

`ALLOWED_SEARCH_DOMAINS`

The agent retrieves search-result information. This should not be confused with independently reading and validating every complete regulatory circular.

## **8.2 Difference between Agent 1 and Agent 2**

| Parameter          | Agent 1                    | Agent 2                                  |
| ------------------ | -------------------------- | ---------------------------------------- |
| Information source | Policy documents           | Public websites                          |
| Retrieval method   | RAG                        | Internet search                          |
| Tool               | search_documents           | search_web                               |
| Information type   | Policy-specific conditions | External regulatory guidance             |
| References         | Document name and location | Website URLs                             |
| API dependency     | OpenAI                     | OpenAI and Serper                        |
| Example            | What does my policy say?   | What public claim guidance is available? |

Both agents complement each other. The web findings should not automatically override the terms of the user's actual policy.

# **9. Agent 3 — Documentation Agent architecture**

[AI Girl Writing Note Images - Royalty-Free AI Visuals & Art | IconScout](https://images.openai.com/static-rsc-4/yn_TRjl7FA3APL5uSjXO0fvr0vE_5eMxG69EbymvSUEnamowwSgRJxuL4YWsPM5tkLpHT6dQZ5m5CzwLm7K1kGnJYlq_20JraJpsmTtlUCLsfPtA4udb_nJi2z9yzaxhMp9mAlADrK61QPqpEu1HMvMpvfGQ-vLWwxoS1ezUjqo?purpose=inline)

## **Documentation Agent**

Data Recording and Verification Agent

Tool: save_answersTechnology: Python, JSON Lines, Google Sheets API and gspread

Agent 3 performs the administrative work of recording the enquiry.

Unlike the previous two agents, its main responsibility is not to generate another insurance answer.

## **Agent 3 data flow**

## **9.1 What is deterministic Python logic?**

An AI model can generate slightly different answers when asked to repeat or summarize information.

For data recording, this is not desirable.

Suppose Agent 1 produces:

> The fictional policy specifies a 24-month waiting period.

Agent 3 must save exactly that statement, rather than rewriting it as another interpretation.

Your application solves this by capturing the first two task outputs through callbacks and using Python to control the actual record contents.

The AI agent requests the save operation, but Python decides exactly what data is written.

This is a good example of combining **AI flexibility with conventional programming reliability**.

## **9.2 What is the no-argument tool?**

Your `save_answers` tool does not require Agent 3 to provide the query or answers again.

Those values are already available in the application context.

Conceptual tool invocation

```
save_answers()
```

**Python internally retrieves:**

&#x20;Original user enquiry

&#x20;Agent 1 exact output

&#x20;Agent 2 exact output

&#x20;Processing statuses

&#x20;Enquiry ID and timestamp

This also prevents the model from accidentally replacing the answers with its own rewritten versions.

If Agent 3 skips the tool, the background worker invokes the same save routine as a fallback.

# **10. Data storage architecture**

Your application uses two storage destinations.

**Local storage**

`answers.txt`

Stores the enquiry and complete responses on the computer running Streamlit.

Format: JSON Lines

**Cloud storage**

Google Sheets

Maintains an online enquiry register accessible to authorized users.

Optional integration

## **10.1 What is JSON Lines?**

JSON Lines is a file format where each line contains one complete JSON record.

Instead of writing unstructured paragraphs, the application stores enquiries in a machine-readable format.

A simplified example:

```
{"enquiry_id":"CLM-001","user_query":"Knee replacement waiting period?","policy_answer":"24 months under demo policy","web_answer":"Research findings","policy_status":"Retrieved","web_status":"Retrieved"}
{"enquiry_id":"CLM-002","user_query":"Reimbursement documents?","policy_answer":"Policy document checklist","web_answer":"Web search unavailable","policy_status":"Retrieved","web_status":"Failed"}
```

Each line represents one enquiry. Python can read and process these records individually.

## **10.2 Google Sheets structure**

Your current implementation records seven fields.

**ClaimAssist AI**

Claim_Enquiry_Register

| A              | B             | C              | D                 | E              | F                 | G              |
| -------------- | ------------- | -------------- | ----------------- | -------------- | ----------------- | -------------- |
| **Enquiry ID** | **Timestamp** | **User Query** | **Policy Answer** | **Web Answer** | **Policy Status** | **Web Status** |
| CLM-001        | 29-Nov        | Knee surgery   | 24 months         | Web findings   | Retrieved         | Retrieved      |
| CLM-002        | 29-Nov        | Reimbursement  | Checklist         | Unavailable    | Retrieved         | Failed         |
| CLM-003        | 29-Nov        | Coverage       | Policy findings   | Web findings   | Retrieved         | Retrieved      |

Claim_Enquiry_Register

Illustrative spreadsheet data, not actual saved customer records.

## **10.3 What is gspread?**

`gspread` is a Python library that simplifies communication with Google Sheets.

Without gspread, you would need to construct and manage Google Sheets API requests directly.

With gspread, Python can perform operations such as opening a spreadsheet, creating a worksheet, adding rows and reading existing values.

## **10.4 How is the Google Sheets connection authenticated?**

**Google Cloud Project**Google Sheets API is enabled

**Service Account**An application-specific Google identity

**JSON Credential File**Contains the credentials used for authentication

**Spreadsheet Permission**Service account receives Editor access

**Python gspread**Uses authorized credentials to connect

**Google Sheets**Application writes and reads enquiry records

A service account is similar to creating a dedicated employee login for your application rather than sharing your personal Google login credentials.

## **10.5 Record verification**

One of the strongest features in your updated README is that the application does not simply write a record and assume success.

It reads the saved record back and verifies the contents.

Prepare enquiry record

Write record

Read saved record

Compare expected and actual values

**Values match**

Report verified success

**Values differ**

Report verification issue

According to your README, the Google Sheets integration has been tested against a real spreadsheet using synthetic data, including successful verification of all seven fields.

That is a documented test result from your project, rather than an independent test I performed.

# **11. Background processing and real-time UI architecture**

This is one of the most important technical concepts in ClaimAssist AI because it enables the live working-agent experience you designed.

## **11.1 Why is background processing required?**

Imagine that processing the three agents takes some time.

If the entire workload executes in the same UI thread, the interface may be unable to continuously update while waiting for AI and external API responses.

Instead, your application creates a background worker thread.

The backend performs the work while the frontend receives progress updates.

In simple terms, the customer service counter remains available while employees work in the back office.

## **11.2 What is the event queue?**

An event queue is a communication channel through which the background worker sends status messages to the frontend.

For example:

```
{
  "agent": "Policy Analyst",
  "status": "running",
  "message": "Retrieving policy documents"
}
```

This is an illustrative event structure.

The UI reads the message and highlights the Policy Analyst card.

When Agent 1 finishes, another event is sent to mark it completed. Agent 2 then becomes active.

## **11.3 What happens every 0.7 seconds?**

Your Streamlit frontend checks the event queue approximately every 700 milliseconds while the job is running.

This is called **polling**.

Illustrative event polling sequence. Actual agent processing durations vary.

The polling interval does not control how fast the AI agents perform their tasks. It only determines how frequently the interface checks for updates.

Your architecture does not require WebSockets or Server-Sent Events because an in-process event queue and Streamlit polling are sufficient for this prototype.

## **11.4 Agent execution states**

| Stage               | Agent 1    | Agent 2    | Agent 3    |
| ------------------- | ---------- | ---------- | ---------- |
| Before enquiry      | Waiting    | Waiting    | Waiting    |
| Policy analysis     | Processing | Waiting    | Waiting    |
| Regulatory research | Completed  | Processing | Waiting    |
| Documentation       | Completed  | Completed  | Processing |
| Successful finish   | Completed  | Completed  | Completed  |

Only the agent performing the current task is highlighted. The visual status should be driven by actual processing events, not simulated completion timers.

# **12. Complete end-to-end business workflow**

Consider the sample enquiry provided in your README:

> Under the Demo Health Cover policy, what is the waiting period for knee replacement, and which documents are required for reimbursement?

1. **User submits the enquiry**

   Streamlit captures the question and checks whether a PDF has been uploaded.
2. **Application selects the knowledge source**

   If a PDF has been uploaded, that PDF is searched independently. Otherwise, the bundled knowledge base is selected.
3. **Background worker starts**

   The application initiates the job and prepares the document information for retrieval.
4. **Agent 1 performs policy analysis**

   The agent uses RAG to retrieve relevant passages. GPT-4o mini prepares the policy-based answer with references.
5. **Agent 1 callback captures the answer**

   The policy result becomes available in the UI. The workflow moves to Agent 2.
6. **Agent 2 performs web research**

   Serper searches approved public domains using the public search phrase. The agent prepares web-grounded guidance and URL references.
7. **Agent 2 callback captures the answer**

   The web findings become available in the result tab.
8. **Agent 3 records the enquiry**

   Python collects the original enquiry, both answers and the associated processing statuses.
9. **Record verification**

   The application verifies the local record and, when enabled, the seven Google Sheets fields.
10. **Workflow completes**

    The final recording result is displayed in the Enquiry Record tab, and the user can initiate another enquiry.

# **13. Sequence diagram**

The architecture diagram explains which components are involved. A sequence diagram explains when each component performs its activity.

Simplified sequence diagram. The AI / Tools participant represents OpenAI, RAG and Serper operations collectively.

# **14. API integration architecture**

Your project communicates with three external services.

**ClaimAssist AI Backend**

Python application

**OpenAI**

LLM and embeddings

Required

**Serper**

Web search

Optional

**Google Sheets**

Cloud recording

Optional

| API               | Data sent                                   | Data received                  |
| ----------------- | ------------------------------------------- | ------------------------------ |
| OpenAI Embeddings | Policy text and search question             | Numerical vectors              |
| OpenAI LLM        | Enquiry, instructions and relevant evidence | Generated answers              |
| Serper API        | Public search phrase                        | Titles, snippets and URLs      |
| Google Sheets API | Enquiry record                              | Write and verification results |

There are three external service integrations, with OpenAI serving two different AI capabilities.

# **15. Project folder architecture**

Your updated project follows a modular architecture, where the code is divided according to its responsibilities.

&#x20;**ClaimAssist AI/**

app.py

Main application entry point

agents/

CrewAI agents, tasks and callbacks

core/

Background worker, document loading and embedding index

tools/

Policy retrieval and public web search functions

services/

Job events, local storage and Sheets verification

ui/

Agent cards, results tabs and styles

knowledge_base/

Bundled fictional insurance policy

requirements.txt

Python package dependencies

.env.example

Configuration template

.env

Private API keys and settings

answers.txt

Locally saved enquiry records

README.md

Project and installation documentation

### **Why modular architecture?**

Consider a large ERP application where Loans, Deposits, Accounting and Membership are separated into different modules.

The same principle applies here. Instead of maintaining all the code in one large Python file, each folder handles a particular responsibility.

If you want to change the UI, you primarily work in `ui/`. If you want to change the retrieval algorithm, you work in the relevant `core/` and `tools/` components.

This reduces unnecessary changes to unrelated parts of the application.

# **16. Security and privacy architecture**

Health insurance applications can involve sensitive personal and medical information. Your README correctly limits the prototype to public, fictional or anonymized data.

**Security boundaries**

**Environment variables**OpenAI and Serper API keys are not hardcoded.

**Private credential file**Google service account JSON is kept outside the repository.

**Public search phrase**Serper receives a public topic instead of intentionally forwarding the complete enquiry.

**Approved domains**Restricts search results to configured sources.

**Verified data recording**Confirms that saved records match expected values.

**Git repository protection**Credentials and enquiry records must not be committed.

## **Where does the user's data travel?**

| Destination   | Information received                                          |
| ------------- | ------------------------------------------------------------- |
| OpenAI        | User enquiry and policy text used for analysis and embeddings |
| Serper        | Public search phrase                                          |
| Local file    | Original enquiry and both answers                             |
| Google Sheets | Original enquiry, both answers and record fields when enabled |

**Important privacy limitation:** Removing common identifier patterns from a public search phrase does not guarantee complete anonymization. Users should review the public topic before submission. The README also does not establish strict isolation of all LLM task context between Agent 1 and Agent 2.

For this reason, the application should not yet be treated as a production system for confidential medical records.

# **17. Exception handling architecture**

A reliable application should handle unsuccessful operations instead of working only in ideal conditions.

| Failure scenario                             | Expected application behavior                             |
| -------------------------------------------- | --------------------------------------------------------- |
| OpenAI API key missing                       | Analyze My Claim is disabled                              |
| PDF exceeds 15 MB                            | Upload restriction applies                                |
| Scanned PDF has no text layer                | User must perform OCR before processing                   |
| Relevant policy information unavailable      | Agent 1 should report insufficient evidence               |
| Serper key missing                           | Web findings are unavailable                              |
| Serper search fails                          | Preserve available policy findings and report web failure |
| Google Sheets not configured                 | Use local enquiry recording                               |
| Google Sheets permission denied              | Report spreadsheet recording failure                      |
| Sheets verification fails                    | Do not claim verified success                             |
| Repeated save tool call                      | Reuse the first save result within the same job           |
| Question or answer exceeds Sheets cell limit | Apply the 45,000-character cap; preserve full local text  |
| Existing local records need cloud storage    | Separate backfill is required                             |

Your architecture supports graceful handling of optional-service failures. However, a fatal OpenAI or CrewAI execution error could still interrupt the entire workflow; the README does not establish recovery from every possible failure.

# **18. Deployment architecture**

The current application runs locally rather than on a dedicated production server.

### **What runs locally and what runs in the cloud?**

| Local computer            | External cloud services   |
| ------------------------- | ------------------------- |
| Streamlit frontend        | OpenAI LLM                |
| Python backend            | OpenAI embedding model    |
| CrewAI orchestration      | Serper search service     |
| PDF extraction            | Google Sheets             |
| NumPy similarity search   | Google API authentication |
| Threading and event queue |                           |
| Policy documents          |                           |
| Local enquiry records     |                           |

Although the application runs locally, it requires internet connectivity for its AI model and enabled external API services.

# **19. Traditional application concepts vs AI application concepts**

This comparison will help you relate ClaimAssist AI architecture to familiar software development concepts.

| Traditional application      | ClaimAssist AI equivalent               |
| ---------------------------- | --------------------------------------- |
| User interface               | Streamlit                               |
| Application controller       | Python job controller                   |
| Business logic               | Python functions and agent instructions |
| Workflow engine              | CrewAI                                  |
| Employee role                | AI Agent role                           |
| Business process             | CrewAI Task                             |
| External service integration | Agent Tool                              |
| Knowledge repository         | Insurance policy documents              |
| Search index                 | Embedding index                         |
| Search condition             | Cosine similarity                       |
| Application event            | Agent execution event                   |
| Background job               | Worker thread                           |
| Transaction completion       | Task callback                           |
| Database record              | JSON Line / Google Sheets row           |
| Audit verification           | Saved-record readback                   |
| Configuration file           | `.env`                                  |

The fundamental difference is that traditional applications primarily execute predefined business rules, whereas ClaimAssist AI combines predefined rules with AI-based information retrieval and language generation.

# **20. Classification of the technologies used**

Your project demonstrates a combination of six major technology areas.

**Generative AI**

GPT-4o mini understands enquiries and generates human-readable answers.

**Agentic AI**

Three specialized agents perform tasks using designated tools.

**Retrieval-Augmented Generation**

Retrieves relevant policy evidence before generating the answer.

**API Integration**

Connects the application with OpenAI, Serper and Google Sheets.

**Asynchronous UI Processing**

Background worker and event queue maintain live progress visibility.

**Data Automation**

Automatically records and verifies enquiry information.

## **What makes this an Agentic AI application?**

A normal chatbot primarily receives questions and generates answers.

ClaimAssist AI has specialized agents that use tools to perform activities beyond generating text. They retrieve information, search external systems and initiate data recording.

However, your project uses a predefined sequential workflow rather than fully autonomous planning.

The most accurate technical classification is:

**A tool-enabled, sequential multi-agent RAG application with human-visible execution monitoring and verified data persistence.**

# **21. Architecture review — strengths and limitations**

Based on the updated README, these are the key strengths and areas for future improvement.

| Area                 | Current strength                             | Future improvement                          |
| -------------------- | -------------------------------------------- | ------------------------------------------- |
| Frontend             | Lightweight Streamlit UI                     | Further UI customization                    |
| AI orchestration     | Clear separation of agent responsibilities   | More advanced conditional workflows         |
| RAG                  | Evidence-based document retrieval            | Hybrid search and reranking                 |
| Knowledge base       | Uploaded PDF isolation                       | Policy version and product-level management |
| Retrieval            | Configurable cosine similarity               | Calibrated retrieval evaluation             |
| Web research         | Approved domain filtering                    | Full regulatory circular retrieval          |
| Recording            | Exact captured answers                       | Centralized database                        |
| Data verification    | Local and Sheets readback                    | Persistent transactional auditing           |
| Duplicate prevention | Repeated saves within a job controlled       | Cross-session submission idempotency        |
| Privacy              | Public search topic and identifier scrubbing | Stronger anonymization and access controls  |
| Monitoring           | Real-time agent highlighting                 | Centralized operational monitoring          |
| Deployment           | Simple local execution                       | Docker and cloud hosting                    |

The current architecture is well suited for a Buildathon prototype. It is not necessary to add a large database, microservices or complex frontend frameworks simply to increase the number of technologies used.

# **22. Future enterprise architecture**

If you later want to transform ClaimAssist AI into a production-grade health insurance assistance platform, the following architecture could be considered.

**Customer Portal / Mobile Application**

**Authentication and API Gateway**

Authorized access and security

### **Multi-Agent AI Engine**

Policy Analyst

Regulatory Researcher

Documentation Agent

Medical Bill Analyzer

Claim Validation Agent

Human Review Agent Interface

Vector Database

Policy knowledge

MySQL / PostgreSQL

Enquiry records

Insurer APIs

Authorized claim services

**Security · Audit Logs · Analytics · Monitoring**

Proposed future architecture — these additional components are not part of the current README implementation.

# **23. Frequently asked technical questions about your project**

1\. Which LLM is used in ClaimAssist AI?

2\. Which embedding model is used?

3\. Which vector database is used?

4\. Is CrewAI an LLM?

5\. Are the three agents executed simultaneously?

6\. Is the application using RAG?

7\. Does RAG train the OpenAI model?

8\. Which database is used?

9\. Does the application require FastAPI?

10\. How is the working agent highlighted?

11\. How does Google Sheets communicate with Python?

12\. What if Google Sheets fails?

13\. Can Agent 3 modify the other agent answers?

14\. Is this a claim approval system?

15\. Is this a production-ready application?

# **24. How to explain your project during the Buildathon**

You can explain the architecture using the following presentation script.

ClaimAssist AI is a multi-agent health insurance claim assistance platform developed using Python, Streamlit, CrewAI and OpenAI.

The objective of the application is to help insurance policyholders understand policy conditions, claim requirements and applicable public regulatory guidance without manually searching lengthy documents and multiple websites.

The frontend is developed using Streamlit, which provides a simple and interactive user interface where users can enter their questions and upload insurance policy PDFs.

The backend is developed using Python 3.13, and CrewAI is used to orchestrate three specialized AI agents in a sequential workflow.

The first agent is the Policy Analyst. It uses Retrieval-Augmented Generation to retrieve relevant information from insurance policy documents. PyMuPDF extracts the document text, OpenAI embeddings convert the text into vectors, and NumPy cosine similarity identifies the most relevant policy passages. GPT-4o mini then generates a policy-based answer with supporting references.

The second agent is the Regulatory Researcher. It uses the Serper API to retrieve relevant public information from approved websites such as IRDAI and the Council for Insurance Ombudsmen. It provides external guidance with supporting website references.

The third agent is the Documentation Agent. It records the original user enquiry and exact responses generated by the first two agents in a local text file and optionally in Google Sheets. The application verifies the saved values before confirming successful recording.

One of the key differentiators of our application is its real-time agent monitoring capability. CrewAI runs in a background worker, while Streamlit polls an event queue every 0.7 seconds. This allows users to see which agent is currently working and review each result as it becomes available.

The application demonstrates generative AI, agentic AI, RAG, external API integrations, asynchronous processing and automated data persistence in one practical business solution.

ClaimAssist AI is designed to provide preliminary insurance claim assistance and does not replace the insurer's formal claim approval process.

## **25. Final architecture summary**

# **ClaimAssist AI**

Multi-Agent Health Insurance Intelligence

What is the frontend?

Streamlit + HTML + CSS

What is the backend?

Python 3.13

Who manages the agents?

CrewAI

Who provides intelligence?

OpenAI GPT-4o mini

How are documents processed?

PyMuPDF + Chunking

How is meaning represented?

OpenAI Embeddings

How is information retrieved?

NumPy Cosine Similarity

How is external information retrieved?

Serper API

How are tasks executed?

Sequential CrewAI workflow

How is live progress maintained?

Threading + Queue + Polling

Where is information stored?

JSON Lines + Google Sheets

How is cloud storage integrated?

gspread + Google Sheets API

How is data integrity maintained?

Deterministic save + Readback verification

**Analyze**

Policy intelligence

**Research**

Web intelligence

**Record**

Data intelligence

Three specialized agents. One intelligent health insurance assistance platform.

This architectural assessment is based on your updated README, rather than an independent inspection of the latest source code. I have distinguished the current implementation from proposed enterprise enhancements and avoided including technologies that are not part of your documented project.

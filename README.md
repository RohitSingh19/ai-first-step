# AI First Step

This repository is a small hands-on learning project for working with the OpenAI Python SDK. It includes:

- basic chat completion examples
- streaming and async examples
- a few reusable API patterns
- a simple retrieval-augmented generation (RAG) demo built with ChromaDB

The project is best treated as a guided practice repo. Start with the simple scripts in the root, then move to the API patterns, and finally run the RAG pipeline.

## What This Repo Covers

- calling the OpenAI Chat Completions API
- loading secrets from a `.env` file
- streaming responses token by token
- making async API calls with `AsyncOpenAI`
- forcing structured JSON responses
- retrying failed requests with exponential backoff
- estimating token usage before sending requests
- embedding documents and storing them in ChromaDB
- answering questions over local HR policy documents using RAG

## Project Structure

```text
ai-first-step/
├── first_call.py
├── streaming_response.py
├── async_response.py
├── requirements.txt
├── api-patterns/
│   ├── valid-json-only.py
│   ├── retry-exponential-backoff.py
│   └── token-countin.py
└── rag-pipeline/
    ├── rag_hr.py
    ├── query.py
    ├── embed.py
    ├── chroma_setup.py
    └── data/
        ├── leave_policy.txt
        ├── payroll_guide.txt
        ├── onboarding_sop.txt
        ├── benefits_handbook.txt
        └── code_of_conduct.txt
```

## Prerequisites

- Python 3.10+
- an OpenAI API key
- internet access for OpenAI API calls

## Setup

### 1. Clone the repository

```powershell
git clone <your-repo-url>
cd ai-first-step
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv ai-venv
.\ai-venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

Current dependencies:

- `openai`
- `chromadb`
- `python-dotenv`
- `tiktoken`

### 4. Create the `.env` file

Create a file named `.env` in the project root:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

The repo already ignores `.env`, so your key should not be committed.

## Recommended Learning Order

The code is easiest to understand if you follow it in this order.

### Step 1. Test the API connection

Run:

```powershell
python first_call.py
```

What it shows:

- basic `OpenAI()` client usage
- a simple chat completion request
- how to read `response.choices[0].message.content`
- token and rough cost output

### Step 2. Try streaming output

Run:

```powershell
python streaming_response.py
```

What it shows:

- `stream=True`
- iterating over partial chunks
- building the final response from streamed deltas

### Step 3. Try async requests

Run:

```powershell
python async_response.py
```

What it shows:

- `AsyncOpenAI`
- `asyncio.gather(...)`
- concurrent processing of multiple records
- parsing JSON returned by the model

### Step 4. Explore API patterns

These examples are slightly more practical and reusable.

#### 4.1 Valid JSON only

```powershell
python api-patterns\valid-json-only.py
```

What it shows:

- `response_format={"type": "json_object"}`
- safer parsing of structured model output

#### 4.2 Retry with exponential backoff

```powershell
python api-patterns\retry-exponential-backoff.py
```

What it shows:

- retrying rate-limit and transient API failures
- backoff timing with `1s`, `2s`, `4s`, etc.
- which errors should and should not be retried

Note:

This file defines the retry helper but does not include a full runnable `main()` flow. Treat it as a reusable pattern rather than a complete demo script.

#### 4.3 Estimate token usage before sending

```powershell
python api-patterns\token-countin.py
```

What it shows:

- token counting with `tiktoken`
- a rough cost estimate before making a request
- how to reject oversized prompts early

### Step 5. Run the RAG demo

The RAG example has two phases:

1. ingest the HR documents into ChromaDB
2. query the stored content

Important:

Run both RAG commands from the repository root. Do not `cd` into `rag-pipeline` first.

Correct:

```powershell
python rag-pipeline\rag_hr.py
python rag-pipeline\query.py
```

Avoid:

```powershell
cd rag-pipeline
python rag_hr.py
```

That will break the relative data paths used by the current ingestion script.

#### 5.1 Ingest the HR policy files

Run:

```powershell
python rag-pipeline\rag_hr.py
```

What it does:

- loads files from `rag-pipeline/data/`
- chunks each document by word count
- generates embeddings with `text-embedding-3-small`
- stores the chunks in a local ChromaDB collection named `hr_knowledge_base`

Expected result:

- you should see log lines showing each HR document being chunked and stored
- a local `chroma_db/` folder will be created or updated in the project root

#### 5.2 Query the HR knowledge base

Run:

```powershell
python rag-pipeline\query.py
```

What it does:

- embeds the incoming question
- retrieves relevant chunks from ChromaDB
- sends the retrieved context to `gpt-4o-mini`
- returns a JSON answer including confidence and escalation guidance

What to expect:

- debug output showing how many chunks were found
- answers for leave, payroll, onboarding, and general policy questions
- low-confidence fallback behavior when retrieval quality is weak

## Correct Run Order for New Users

If someone downloads this repository for the first time, this is the best order to follow:

1. clone the repo
2. create and activate the virtual environment
3. install `requirements.txt`
4. create the `.env` file with `OPENAI_API_KEY`
5. run `first_call.py`
6. run `streaming_response.py`
7. run `async_response.py`
8. run the scripts in `api-patterns/`
9. run `python rag-pipeline\rag_hr.py`
10. run `python rag-pipeline\query.py`

That sequence moves from the smallest example to the most complete workflow.

## RAG Notes

- The RAG documents are local sample HR policy files stored in `rag-pipeline/data/`.
- ChromaDB persistence is local and file-based.
- The collection name is `hr_knowledge_base`.
- Retrieval uses embeddings from `text-embedding-3-small`.
- Answer generation uses `gpt-4o-mini`.
- Low-confidence matches are intentionally rejected to avoid unsafe HR answers.

## Common Issues

### Missing API key

Symptom:

- OpenAI client initialization works, but requests fail with an authentication error

Fix:

- confirm `.env` exists in the repo root
- confirm it contains `OPENAI_API_KEY=...`
- make sure the virtual environment is active before running scripts

### `ModuleNotFoundError`

Symptom:

- a package like `openai`, `chromadb`, or `tiktoken` is missing

Fix:

```powershell
pip install -r requirements.txt
```

### RAG query returns low-confidence answers only

Possible causes:

- you did not run ingestion first
- the local ChromaDB directory is empty or stale
- the current question does not match the sample HR documents well

Fix:

```powershell
python rag-pipeline\rag_hr.py
python rag-pipeline\query.py
```

### Running RAG scripts from the wrong directory

The ingestion script currently expects to be run from the repo root because it reads paths like:

- `rag-pipeline/data/leave_policy.txt`

So use:

```powershell
python rag-pipeline\rag_hr.py
```

not:

```powershell
cd rag-pipeline
python rag_hr.py
```

## What You Learn From This Repo

By the end of this repository, a new user should understand:

- how to make synchronous and asynchronous OpenAI API calls
- how to stream model output
- how to enforce JSON output
- how to think about retries and token costs
- how a basic RAG system is structured end-to-end

## Suggested Next Improvements

- add a `main()` example to `api-patterns/retry-exponential-backoff.py`
- add a single command-line entry point for running each example
- make `rag_hr.py` path handling independent of the current working directory
- add tests for the chunking and retrieval logic
- rotate any previously exposed API keys before publishing the repository

## Disclaimer

This is a learning/demo repository. The RAG workflow is intentionally simple and is not production-ready without stronger error handling, evaluation, security review, and configuration management.
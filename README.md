## RAGassistant

A small, local-first **Retrieval-Augmented Generation (RAG)** demo: you ingest documents into a local **Chroma** vector database, then ask questions and get answers grounded in the retrieved chunks.

Thanks to **Pixegami** — this project is heavily inspired by his RAG tutorials and workflow.

## How it works ( in a nutshell )

- **Ingest**: load files from `docs/` ( .md, .txt, .pdf ), split into chunks, embed them, and store in **Chroma** (`./chroma/`).
- **Query**: embed your question, retrieve the most similar chunks from Chroma, and pass them as “context” to an **Ollama** LLM (I used `deepseek-r1:latest`).
- **Output**: prints the answer plus the sources (file/page/chunk id + similarity score).

## Project layout

- **`ingest.py`**: builds/updates the local Chroma DB from your documents (combined `docs/`)
- **`rag_query.py`**: asks questions against the DB
- **`embeddings.py`**: embedding function used by both ingest/query
- **`convert_mdx_to_md.py`**: helper to convert `.mdx` files into plain `.md` (optional)

## Setup

1) Create a virtualenv and install deps:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2) Install and run Ollama, then pull the models you want:

```bash
ollama pull deepseek-r1:latest
```

## Add your documents

Put your knowledge files here (everything is under `docs/` now):

- `docs/` for PDFs/MD/TXT you want to ingest

## Build the vector DB

```bash
python3 ingest.py --reset
```

This writes a local Chroma DB under `./chroma/`.

## Ask questions

```bash
python3 rag_query.py "How much money does a Monopoly player start with?"
```

Filter retrieval to a specific file name substring:

```bash
python3 rag_query.py "How many points for the longest train?" --source-contains "ticket_to_ride.pdf"
```

## Notes / troubleshooting

- If you see “No results found”, run `python3 ingest.py --reset` first.
- `chroma/` is local state and is intentionally ignored by git.

# Mindvault

[![Deploy Mindvault to EC2](https://github.com/shovo896/Mindvault/actions/workflows/cicd.yaml/badge.svg)](https://github.com/shovo896/Mindvault/actions/workflows/cicd.yaml)

**A private, document-grounded chat workspace.** Upload a PDF or text file, then ask questions about the material through a Groq-powered chat interface.

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#interactive-api-simulation">Try the simulation</a> ·
  <a href="#docker">Docker</a> ·
  <a href="#deployment">Deployment</a>
</p>

```mermaid
flowchart LR
    A[Upload PDF or TXT] --> B[Chunk and persist document]
    B --> C[Local retrieval]
    C --> D[Groq answer]
    D --> E[Mindvault chat UI]
```

## What it does

- Upload `.pdf` and `.txt` documents up to 25 MB.
- Persist document chunks in a local `vector_store/` directory.
- Retrieve relevant chunks for every question.
- Generate grounded answers through Groq.
- Provide a responsive, chat-first browser interface.

## Quick start

**Prerequisites:** Python 3.11+ and a Groq API key.

```bash
git clone https://github.com/shovo896/Mindvault.git
cd Mindvault
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and replace the placeholder value:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Start Mindvault:

```bash
python main.py
```

Open [http://127.0.0.1:5050](http://127.0.0.1:5050) and upload a document with the **+** button.

> Never commit `.env` or paste API keys into issues, chat, logs, or source files.

## Interactive API simulation

GitHub README files cannot execute browser JavaScript. The expandable simulations below are real, copy-ready calls to the running Mindvault API.

<details open>
<summary><strong>1. Check the knowledge library</strong></summary>

```bash
curl http://127.0.0.1:5050/status
```

Example response:

```json
{"sources": 0}
```
</details>

<details>
<summary><strong>2. Upload and index a document</strong></summary>

```bash
curl -X POST http://127.0.0.1:5050/upload \
  -F "file=@./research-notes.txt"
```

Example response:

```json
{
  "message": "Document indexed successfully.",
  "chunks": 3
}
```
</details>

<details>
<summary><strong>3. Ask Mindvault a question</strong></summary>

```bash
curl -X POST http://127.0.0.1:5050/ask \
  --data-urlencode "question=What are the key findings?"
```

Example response:

```json
{
  "answer": "Mindvault returns an answer grounded in the matching uploaded chunks."
}
```
</details>

<details>
<summary><strong>4. Use the browser UI</strong></summary>

1. Open `http://127.0.0.1:5050`.
2. Select **+** beside the composer and upload a PDF or TXT file.
3. Wait for the indexing confirmation in the chat stream.
4. Ask a question and press <kbd>Enter</kbd>. Use <kbd>Shift</kbd> + <kbd>Enter</kbd> for a new line.
</details>

## API reference

| Route | Method | Purpose |
| --- | --- | --- |
| `/` | `GET` | Chat workspace |
| `/status` | `GET` | Stored chunk count |
| `/upload` | `POST` | Index a PDF/TXT multipart file named `file` |
| `/ask` | `POST` | Answer a `question` from form data or JSON |

## Docker

Build and run locally. The named volume preserves your document index across container restarts.

```bash
docker build -t mindvault .
docker run --rm -p 5050:5050 \
  --env-file .env \
  -v mindvault_data:/app/vector_store \
  mindvault
```

Then open [http://127.0.0.1:5050](http://127.0.0.1:5050).

## Deployment

Pushing to `main` starts the **Deploy Mindvault to EC2** workflow.

| Repository secret | Used for |
| --- | --- |
| `AWS_ACCESS_KEY` | AWS authentication |
| `AWS_SECRET_KEY` | AWS authentication |
| `AWS_DEFAULT_REGION` | AWS region |
| `ECR_REPO` | Amazon ECR repository name |
| `OPENAI_API_KEY` | Existing secret name; injected into the container as `GROQ_API_KEY` |

The EC2 self-hosted runner pulls the ECR image, exposes port `5050`, and retains the index in the `mindvault_data` Docker volume.

## Project structure

```text
.
├── main.py                   # Flask routes and document ingestion
├── services/llm_service.py   # Grounded Groq responses
├── model/vectorstore.py      # Persistent local retrieval store
├── template/index.html       # Chat-first UI
├── static/                   # CSS and browser interaction code
├── Dockerfile
└── .github/workflows/        # EC2 deployment workflow
```

## Security

- Keep API keys only in `.env` locally or GitHub Actions Secrets in CI/CD.
- Rotate a key immediately if it is exposed.
- `vector_store/` is local application data; back it up separately if the knowledge library is important.

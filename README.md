# Document Search API

A local semantic document search system built with **FastAPI, Ollama, and Qdrant**. It supports document ingestion, text chunking, vector embedding, similarity-based retrieval, metadata filtering, and retrieval evaluation.

The project uses locally hosted models and local vector storage, avoiding paid embedding APIs and cloud database dependencies.

## 1. Project Overview

The Document Search API allows users to upload documents and search their contents using natural-language queries.

Instead of relying only on exact keyword matching, the system converts document chunks and search queries into vector embeddings and retrieves semantically similar content.

### Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| API framework | FastAPI |
| Embedding model | Ollama `nomic-embed-text:latest` |
| Embedding dimensions | 768 |
| Vector database | Qdrant |
| PDF extraction | PyMuPDF |
| DOCX extraction | python-docx |
| Validation | Pydantic |
| Testing | Pytest |
| Evaluation | Custom retrieval evaluation scripts |

## 2. Architecture

```text
                  Client
                    |
                    v
               FastAPI API
                    |
          +---------+---------+
          |                   |
          v                   v
      Search API         Documents API
          |                   |
          v                   v
     SearchService     DocumentService
          |                   |
          +---------+---------+
                    |
                    v
             EmbeddingService
                    |
                    v
             Local Ollama
                    |
                    v
             Vector Embeddings
                    |
                    v
               Qdrant
          (Local Vector Storage)
```

### Search workflow

1. The client submits a natural-language query.
2. FastAPI validates the request.
3. The API authenticates the request using an API key.
4. The embedding service converts the query into a vector.
5. Qdrant searches for similar document chunks.
6. Matching chunks are returned with their source, page, section, score, and text.

### Document ingestion workflow

1. The client uploads a PDF, DOCX, or TXT file.
2. The API validates the file extension and content.
3. The document service extracts its text.
4. Extracted text is divided into overlapping chunks.
5. Ollama generates an embedding for each chunk.
6. Qdrant stores the vectors and their metadata.

## 3. Project Structure

```text
document-search-api-assessment/
|
|-- app/
|   |-- api/
|   |   |-- documents.py
|   |   |-- health.py
|   |   |-- search.py
|   |
|   |-- database/
|   |   |-- qdrant_store.py
|   |
|   |-- schemas/
|   |   |-- documents.py
|   |   |-- search.py
|   |
|   |-- services/
|   |   |-- chunking_service.py
|   |   |-- document_service.py
|   |   |-- embedding_service.py
|   |   |-- search_service.py
|   |
|   |-- config.py
|   |-- security.py
|   |-- main.py
|
|-- data/
|   |-- evaluation/
|   |   |-- corpus/
|   |   |-- results/
|   |   |-- evaluation_questions.json
|   |
|   |-- uploads/
|
|-- experiments/
|
|-- scripts/
|   |-- benchmark_latency.py
|   |-- create_evaluation_corpus.py
|   |-- run_retrieval_evaluation.py
|
|-- tests/
|
|-- .env.example
|-- .gitignore
|-- requirements.txt
|-- README.md
```

Local runtime storage, uploaded documents, virtual environments, and secrets are excluded from Git.

## 4. Installation and Setup

### Prerequisites

- Python 3.14 or a compatible Python version.
- Ollama installed and running.
- Git.
- The `nomic-embed-text:latest` embedding model.

### Step 1: Clone the repository

```powershell
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd document-search-api-assessment
```

### Step 2: Create a virtual environment

```powershell
python -m venv .venv

.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```powershell
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### Step 4: Prepare Ollama

Download the embedding model:

```powershell
ollama pull nomic-embed-text:latest
```

Ensure the Ollama service is running.

Default Ollama endpoint:

```text
http://localhost:11434
```

### Step 5: Configure environment variables

Create the local environment file:

```powershell
Copy-Item .env.example .env
```

Edit `.env`:

```env
APP_NAME=Document Search API

OLLAMA_HOST=http://localhost:11434
EMBEDDING_MODEL=nomic-embed-text:latest
EMBEDDING_DIMENSION=768

QDRANT_PATH=./qdrant_storage
COLLECTION_NAME=document_chunks

API_KEY=replace-with-your-local-api-key
```

Use your own API key. Do not commit `.env` to Git.

### Step 6: Start the application

```powershell
uvicorn app.main:app --reload
```

Application address:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

Health endpoint:

```text
http://127.0.0.1:8000/health
```

## 5. API Documentation

Protected endpoints require this HTTP header:

```http
X-API-Key: your-local-api-key
```

### 5.1 Health Check

**GET** `/health`

Checks the application health response.

Authentication: Not required.

Example:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

### 5.2 Search Documents

**POST** `/search`

Authentication: Required.

Example request:

```json
{
  "query": "What is the annual paid leave policy?",
  "top_k": 5,
  "min_score": 0.0
}
```

Example PowerShell request:

```powershell
$API_KEY = "your-local-api-key"

$body = @{
    query = "What is the annual paid leave policy?"
    top_k = 5
    min_score = 0.0
}

Invoke-RestMethod `
    -Uri "http://127.0.0.1:8000/search" `
    -Method Post `
    -Headers @{"X-API-Key" = $API_KEY} `
    -ContentType "application/json" `
    -Body ($body | ConvertTo-Json)
```

Optional search parameters:

| Parameter | Description |
|---|---|
| query | Natural-language search query |
| top_k | Number of results, between 1 and 20 |
| doc_type | Filter by document type |
| source | Filter by document filename |
| min_score | Minimum similarity score, between 0 and 1 |

Each search result contains:

- Source filename
- Page number
- Section
- Similarity score
- Retrieved text

### 5.3 List Indexed Documents

**GET** `/documents`

Authentication: Required.

Returns the indexed documents and their chunk counts.

```powershell
Invoke-RestMethod `
    -Uri "http://127.0.0.1:8000/documents" `
    -Headers @{"X-API-Key" = $API_KEY}
```

### 5.4 Upload and Index Documents

**POST** `/documents`

Authentication: Required.

Supported formats:

- PDF
- DOCX
- TXT

Example:

```powershell
curl.exe -X POST `
    "http://127.0.0.1:8000/documents" `
    -H "X-API-Key: your-local-api-key" `
    -F "file=@data/evaluation/corpus/hr_policy.pdf"
```

A successful response includes:

- Message
- Source filename
- Document type
- Number of chunks created

### 5.5 Delete an Indexed Document

**DELETE** `/documents/{source}`

Authentication: Required.

Example:

```powershell
Invoke-RestMethod `
    -Uri "http://127.0.0.1:8000/documents/hr_policy.pdf" `
    -Method Delete `
    -Headers @{"X-API-Key" = $API_KEY}
```

### 5.6 API Error Handling

| HTTP status | Meaning |
|---|---|
| 400 | Empty file, invalid input, or invalid document content |
| 401 | API key missing |
| 403 | Invalid API key |
| 415 | Unsupported file format |
| 422 | Request validation failed |
| 503 | Document indexing or deletion failure |

## 6. Task 1 — Semantic Search API

Implemented functionality:

- FastAPI application and REST endpoints.
- Natural-language semantic search.
- Ollama embedding integration.
- Local Qdrant vector storage.
- Query validation using Pydantic.
- Configurable result count.
- Metadata filters.
- Minimum similarity score.
- API-key authentication.
- Health check and indexed document listing.

The embedding model is initialized during application startup rather than reloaded for every request.

**Git commit:** `e0cf658` — Implement semantic document search API.

## 7. Task 2 — Document Ingestion and API Validation

Implemented functionality:

- PDF, DOCX, and TXT ingestion.
- Text extraction.
- Page and section metadata.
- Configurable chunking.
- Overlapping text chunks.
- Vector embedding generation.
- Qdrant indexing.
- Document listing and deletion.
- API error handling.
- Automated API tests.
- Search latency benchmark.

### Chunking configuration

The default chunking configuration is:

| Parameter | Value |
|---|---:|
| Chunk size | 200 words |
| Overlap | 40 words |

Overlapping chunks help preserve context between adjacent text segments.

### Latency benchmark

A local benchmark was performed using 20 search requests.

| Metric | Measured result |
|---|---:|
| Total requests | 20 |
| Average latency | 83.01 ms |
| Minimum latency | 56.54 ms |
| Maximum latency | 372.54 ms |
| p50 latency | 62.58 ms |
| p95 latency | 141.29 ms |

These measurements represent one local benchmark run, not a guaranteed production performance level.

Run the benchmark:

```powershell
python -m scripts.benchmark_latency
```

### Automated tests

Run:

```powershell
pytest -v
```

The Task 2 test run completed successfully with six passing tests.

**Git commit:** `fcbd52e` — Add document ingestion and API validation.

## 8. Task 3 — Retrieval Evaluation and Chunking Experiments

Task 3 evaluates retrieval quality using a controlled document corpus and labeled questions.

### Evaluation corpus

The generated corpus contains four PDF documents:

1. `hr_policy.pdf`
2. `it_security_policy.pdf`
3. `finance_policy.pdf`
4. `engineering_handbook.pdf`

Each document contains three pages.

Evaluation dataset:

- 20 natural-language questions.
- Expected source document.
- Expected page number.
- Retrieval ranking evaluation.

### Generate the evaluation corpus

```powershell
python -m scripts.create_evaluation_corpus
```

### Run retrieval evaluation

```powershell
python -m scripts.run_retrieval_evaluation
```

The evaluation compares two configurations:

| Configuration | Chunk size | Overlap |
|---|---:|---:|
| Baseline | 200 | 40 |
| Small chunks | 60 | 10 |

### Evaluation metrics

**Hit@1:** Whether the expected document and page appear at rank 1.

**Hit@3:** Whether the expected document and page appear within the first three results.

**Hit@5:** Whether the expected document and page appear within the first five results.

**Mean Reciprocal Rank (MRR):** Average reciprocal rank of the first correct retrieval.

### Experimental results

| Configuration | Hit@1 | Hit@3 | Hit@5 | MRR |
|---|---:|---:|---:|---:|
| Baseline | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| Small chunks | 1.0000 | 1.0000 | 1.0000 | 1.0000 |

Both configurations retrieved the expected source and page at rank 1 for all 20 evaluation questions.

No rank-1 retrieval failures were recorded.

Results are saved under:

```text
data/evaluation/results/
```

Important files:

- `baseline_results.csv`
- `baseline_results.json`
- `small_chunks_results.csv`
- `small_chunks_results.json`
- `summary.json`
- `worst_queries.json`

The perfect scores apply to this small, controlled evaluation dataset. They should not be interpreted as proof of perfect retrieval on arbitrary real-world documents.

**Git commit:** `df01bd1` — Add retrieval evaluation and chunking experiments.

## 9. Task 4 — Documentation and Demonstration

Task 4 brings together the implementation, evaluation, setup instructions, and demonstration workflow.

### Five-minute demonstration

**Minute 1 — Start the application**

```powershell
uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

Demonstrate the health endpoint.

**Minute 2 — Upload a document**

Upload `hr_policy.pdf` using the documents endpoint.

Show the successful indexing response.

**Minute 3 — List indexed documents**

Call:

```text
GET /documents
```

Show the indexed document and chunk count.

**Minute 4 — Perform semantic search**

Search for:

```text
What is the annual paid leave policy?
```

Show the retrieved source, page, section, score, and text.

Demonstrate a metadata filter if time permits.

**Minute 5 — Show evaluation results**

Run:

```powershell
python -m scripts.run_retrieval_evaluation
```

Show the baseline and small-chunk comparison and explain Hit@K and MRR.

## 10. Known Limitations

- The evaluation corpus is small and controlled.
- The evaluation results may not generalize to large or diverse document collections.
- DOCX and TXT extraction currently use logical page 1 rather than physical document pagination.
- Scanned PDFs may require OCR, which is not currently implemented.
- Similarity scores are retrieval scores, not calibrated probabilities of correctness.
- The current implementation uses one local embedding model.
- Authentication uses a shared API key rather than individual user accounts.
- The application and Qdrant storage are designed for local execution, not a distributed production deployment.

## 11. Understanding Irrelevant Search Results

Semantic search retrieves content based on embedding similarity. A result may be semantically related without directly answering the question.

Possible improvements include:

- Adjusting `min_score`.
- Using appropriate `top_k` values.
- Applying document type and source filters.
- Experimenting with chunk size and overlap.
- Expanding the evaluation dataset.
- Exploring hybrid keyword and vector search.
- Adding a reranking stage.

These are potential future improvements, not claims about features already implemented.

## 12. Security and Git Practices

- Store API keys in `.env`.
- Never commit secrets.
- Keep virtual environments out of version control.
- Keep local Qdrant runtime storage out of version control.
- Validate uploaded document types.
- Use API-key authentication for protected endpoints.

The repository's `.gitignore` excludes local configuration, runtime storage, and generated cache files.

## 13. Future Improvements

Potential next steps:

- OCR for scanned PDFs.
- Hybrid search.
- Cross-encoder reranking.
- More comprehensive evaluation datasets.
- User-level authentication and authorization.
- Docker-based deployment.
- Monitoring and structured logging.
- Production deployment and load testing.

## 14. Conclusion

This project demonstrates an end-to-end local semantic document search pipeline:

**Document ingestion → Text extraction → Chunking → Embedding generation → Vector storage → Semantic retrieval → Retrieval evaluation.**

It combines API development, document processing, vector databases, embedding models, automated testing, and retrieval-quality measurement in one project.

The implementation uses FastAPI, Ollama, and Qdrant to provide a locally executable document search solution without requiring paid cloud APIs.
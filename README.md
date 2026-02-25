# HistoryBot(HybridRAG): AI-Powered Historical Knowledge Assistant

## Executive Overview

**HistoryBot(HybridRAG)** is a hybrid AI system that answers history-related queries by combining a curated local knowledge base with real-time web search.

**Problem Solved:** Reduces LLM hallucinations and shallow responses by using retrieval-augmented generation.

**Target Users:** Students, educators, and researchers.

**Architecture Rationale:**

* Vector database + embeddings prioritize domain knowledge.
* Web search provides dynamic verification.
* Lightweight embeddings allow local CPU usage.
* Modular backend separates retrieval, inference, and frontend.

---

## AI/ML System Architecture

### Layers

* **Model Layer:**

  * LLM: `llama-3.3-70b-versatile` (Groq ChatGroq)
  * Embeddings: `all-MiniLM-L6-v2` (384 dims, CPU-friendly)
  * Temperature: 0.3

* **Data Processing Layer:**

  * Preprocess `history_data.json`, flatten nested lists, concatenate fields, generate metadata.

* **Vector Database Layer:**

  * Pinecone serverless index (`history-avatar-index`)
  * 384-dimensional embeddings, cosine similarity, metadata: `topic`, `section`.

* **Retrieval Mechanism (RAG):**

  1. Vector semantic search (top-3, threshold 0.5)
  2. DuckDuckGo web search for external verification
  3. Hybrid prompt merges KB + web results

* **API Layer:** FastAPI `/chat` endpoint

* **Client Layer:** HTML/JS frontend with input box, message display, suggested questions

---

## RAG Pipeline Diagram

```mermaid
flowchart TD
    A[User Query] --> B[Preprocessing]
    B --> C[Embedding Generation]
    C --> D[Vector DB Retrieval]
    D --> E[Web Search Verification]
    E --> F[System Prompt Construction]
    F --> G[LLM Inference (ChatGroq)]
    G --> H[Response Post-Processing]
    H --> I[Frontend Display / Suggested Questions]
```

---

## End-to-End Technical Workflow

1. **Data Ingestion:** Load JSON and flatten nested lists.
2. **Preprocessing:** Concatenate topic, section, key_points, examples; extract metadata.
3. **Embedding Generation:** `all-MiniLM-L6-v2` embeddings (384 dims).
4. **Indexing:** Delete old Pinecone index, create new serverless index, upload embeddings.
5. **Query Processing:** Preprocess user input.
6. **Retrieval:** Top-k vector search + similarity threshold filtering.
7. **Prompt Construction:** Merge retrieved KB and web results into system prompt.
8. **Model Inference:** Invoke ChatGroq LLM with temperature 0.3.
9. **Response Post-Processing:** Return answer + suggested questions to frontend.

---

## Model Details

| Component         | Model / Config                         | Provider    | Notes                  |
| ----------------- | -------------------------------------- | ----------- | ---------------------- |
| LLM               | `llama-3.3-70b-versatile`              | Groq        | Controlled generation  |
| Embeddings        | `all-MiniLM-L6-v2`                     | HuggingFace | 384 dimensions         |
| Temperature       | 0.3                                    | N/A         | Reduce hallucinations  |
| Decoding / Tokens | <120 words                             | N/A         | Keeps response concise |
| Hardware          | CPU for embeddings, Groq LLM inference | N/A         | Lightweight            |

---

## Vector Database Design

* **Index Name:** `history-avatar-index`
* **Dimensions:** 384
* **Similarity Metric:** Cosine
* **Metadata:** `topic`, `section`
* **Namespace Strategy:** Single index, metadata-based filtering
* **Scaling:** Pinecone serverless auto-scales

---

## Prompt

* **System Prompt:**

```text
You are a professional history teacher. You are given:
1. Knowledge Base Context
2. Web Search Results

Rules:
- Prefer Knowledge Base information.
- Use Web results to verify and enrich.
- Do NOT contradict Knowledge Base.
- Keep answers <120 words.
KNOWLEDGE BASE: {retrieved_context}
WEB RESULTS: {web_results}
```

* **Hallucination Mitigation:** LLM only answers based on retrieved content; web results verify.
* **Context Control:** Top-k retrieval ensures relevance.

---

## API Design

**Endpoint:** `POST /chat`

**Request Schema:**

```json
{
  "session_stage": "intro" | "chat",
  "message": "User question here"
}
```

**Response Schema:**

```json
{
  "avatar_response": "Generated historical answer",
  "suggested_questions": ["Question1", "Question2", "Question3"]
}
```

**Example:**

```bash
curl -X POST http://127.0.0.1:8000/chat \
-H "Content-Type: application/json" \
-d '{"session_stage":"chat","message":"Who was Akbar?"}'
```

---

## Folder Structure

```
history-avatar-guide/
├─ generate_question.py
├─ ingest.py
├─ main.py
├─ index.html
├─ history_data.json
├─ questions.json
├─ requirements.txt
├─ .env
└─ assets/
```

---

## Installation & Setup

```bash
git clone https://github.com/yourusername/history-avatar-guide.git
cd history-avatar-guide

python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows

pip install -r requirements.txt

# Set environment variables in .env
PINECONE_API_KEY=<your_pinecone_api_key>
GROQ_API_KEY=<your_groq_api_key>

# Generate questions
python generate_question.py

# Upload embeddings to Pinecone
python ingest.py

# Run FastAPI backend
uvicorn main:app --reload
```

---

## Environment Variables

| Variable         | Description                           |
| ---------------- | ------------------------------------- |
| PINECONE_API_KEY | API key for Pinecone vector DB access |
| GROQ_API_KEY     | API key for ChatGroq LLM inference    |

---

## Scalability & Production Considerations

* **Rate Limits:** Apply request throttling for LLM inference.
* **Index Scaling:** Pinecone serverless handles sharding.
* **Caching:** Frequently asked questions can be cached to reduce latency.
* **Cost:** LLM inference is main cost; embeddings are local CPU-friendly.
* **Latency Bottlenecks:** LLM inference and web search.

---

## Limitations

* English only.
* Lightweight embeddings may miss subtle context.
* Web search is non-deterministic.
* LLM dependent on availability of Groq API.

---

## Future Improvements

* Multi-language support.
* Multimedia integration (images, maps, timelines).
* Context window optimization for longer documents.
* Local LLM inference for offline use.
* Adaptive suggestion engine based on user profiles.

---

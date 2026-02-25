import os
import json
import random
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# AI Libraries
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_community.tools import DuckDuckGoSearchRun

# ----------------------------
# 1️⃣ SETUP
# ----------------------------
load_dotenv()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
INDEX_NAME = "history-avatar-index"

# ----------------------------
# 2️⃣ Load Question Bank
# ----------------------------
try:
    with open("questions.json", "r", encoding="utf-8") as f:
        QUESTION_BANK = json.load(f)
        print(f"✅ Loaded {len(QUESTION_BANK)} questions.")
except:
    QUESTION_BANK = []
    print("⚠️ questions.json not found.")

# ----------------------------
# 3️⃣ Initialize AI Components
# ----------------------------
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

vectorstore = PineconeVectorStore(
    index_name=INDEX_NAME,
    embedding=embeddings,
    pinecone_api_key=PINECONE_API_KEY
)

llm = ChatGroq(
    temperature=0.3,
    model_name="llama-3.3-70b-versatile",
    api_key=GROQ_API_KEY
)

search = DuckDuckGoSearchRun()

SIMILARITY_THRESHOLD = 0.5


# ----------------------------
# 4️⃣ Request Model
# ----------------------------
class UserRequest(BaseModel):
    session_stage: str
    message: str = ""


# ----------------------------
# 5️⃣ Chat Endpoint
# ----------------------------
@app.post("/chat")
async def chat_endpoint(req: UserRequest):

    # ---------------- INTRO ----------------
    if req.session_stage == "intro":
        return {
            "avatar_response": (
                "Namaste! I am your hybrid history guide. "
                "I use both my internal archive and verified web sources "
                "to give richer and more accurate explanations."
            ),
            "suggested_questions": [
                "Who was James Mill?",
                "What was the Battle of Plassey?",
                "What is colonialism?"
            ]
        }

    # ---------------- HYBRID RAG ----------------

    # 1️⃣ Retrieve from Knowledge Base
    try:
        docs_with_scores = vectorstore.similarity_search_with_score(
            req.message, k=3
        )
        docs = [
            doc for doc, score in docs_with_scores
            if score < SIMILARITY_THRESHOLD
        ]
        kb_context = "\n\n".join([d.page_content for d in docs])
    except Exception as e:
        print("Pinecone error:", e)
        kb_context = ""

    # 2️⃣ Internet Search
    try:
        web_results = search.run(req.message)
    except Exception as e:
        print("Web search error:", e)
        web_results = ""

    # 3️⃣ If nothing found
    if not kb_context and not web_results:
        return {
            "avatar_response":
                "I could not find reliable information in my archive "
                "or verified sources.",
            "suggested_questions":
                random.sample(
                    [q['text'] for q in QUESTION_BANK],
                    3
                ) if len(QUESTION_BANK) >= 3 else []
        }

    # 4️⃣ Hybrid System Prompt
    system_prompt = f"""
You are a professional history teacher.

You are given:
1. Knowledge Base Context (trusted internal archive)
2. Web Search Results (external verification)

Rules:
- Prefer Knowledge Base information.
- Use Web results to verify and enrich.
- Do NOT contradict Knowledge Base.
- If information differs, mention that sources vary.
- Keep answer clear, structured, and under 120 words.
- Avoid speculation.

KNOWLEDGE BASE:
{kb_context}

WEB RESULTS:
{web_results}
"""

    # 5️⃣ Generate Final Answer
    try:
        response = llm.invoke([
            ("system", system_prompt),
            ("human", req.message)
        ])
        ai_answer = response.content.strip()
    except Exception as e:
        print("LLM error:", e)
        ai_answer = "I am having trouble verifying information right now."

    # 6️⃣ Suggestions (simple version)
    all_qs = [q['text'] for q in QUESTION_BANK]
    next_options = (
        random.sample(all_qs, 3)
        if len(all_qs) >= 3 else all_qs
    )

    return {
        "avatar_response": ai_answer,
        "suggested_questions": next_options
    }

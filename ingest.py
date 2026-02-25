import json
import os
import time
from dotenv import load_dotenv
from pinecone import Pinecone, ServerlessSpec
from langchain_pinecone import PineconeVectorStore
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document

# after running backend
from fastapi.middleware.cors import CORSMiddleware

# 1. Load Keys
load_dotenv()
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
INDEX_NAME = "history-avatar-index"

if not PINECONE_API_KEY:
    raise ValueError("❌ PINECONE_API_KEY is missing from .env file!")

# 2. Setup Free Embeddings (Runs locally on your CPU)
print("⬇️  Loading free embedding model (this may take a minute the first time)...")
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
print("✅ Embedding model ready.")

# 3. Load & Process JSON Data
print("📂 Reading history_data.json...")
try:
    with open("history_data.json", "r", encoding="utf-8") as f:
        # Fix format if multiple JSON blocks were pasted together
        raw_text = f.read().replace("][", ",")
        data = json.loads(raw_text)
except FileNotFoundError:
    print("❌ Error: history_data.json not found! Please create it first.")
    exit()

# Flatten list if needed
if isinstance(data, list) and len(data) > 0 and isinstance(data[0], list):
    flat_data = [item for sublist in data for item in sublist]
else:
    flat_data = data

# Create Documents
documents = []
for entry in flat_data:
    # Create a text blob for the AI to read
    content = f"""
    TOPIC: {entry.get('topic', 'General History')}
    SECTION: {entry.get('section', 'General')}
    KEY POINTS: {', '.join(entry.get('key_points', []))}
    EXAMPLES: {', '.join(entry.get('examples', []))}
    """

    # Metadata for filtering
    meta = {
        "topic": entry.get('topic', ''),
        "section": entry.get('section', ''),
    }
    documents.append(Document(page_content=content, metadata=meta))

print(f"   Prepared {len(documents)} snippets of history.")

# 4. Upload to Pinecone
print("🚀 Connecting to Pinecone...")
pc = Pinecone(api_key=PINECONE_API_KEY)

# DELETE old index if it exists (Crucial: Free embeddings use a different size than OpenAI)
existing_indexes = [i.name for i in pc.list_indexes()]
if INDEX_NAME in existing_indexes:
    print(f"   Deleting old index '{INDEX_NAME}' to reset dimensions...")
    pc.delete_index(INDEX_NAME)
    time.sleep(5)  # Wait for deletion

# Create new index with Dimension 384 (Specific to all-MiniLM-L6-v2)
print("   Creating new index...")
pc.create_index(
    name=INDEX_NAME,
    dimension=384,
    metric="cosine",
    spec=ServerlessSpec(cloud="aws", region="us-east-1")
)

# Upload
print("   Uploading data...")
vectorstore = PineconeVectorStore.from_documents(documents, embeddings, index_name=INDEX_NAME)

print("✅ SUCCESS! Your Avatar's brain is loaded.")
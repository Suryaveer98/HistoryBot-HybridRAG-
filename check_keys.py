import os
from dotenv import load_dotenv
from pinecone import Pinecone
from groq import Groq

# 1. Load the keys
load_dotenv()
pinecone_key = os.getenv("PINECONE_API_KEY")
groq_key = os.getenv("GROQ_API_KEY")

print(f"🔑 Pinecone Key found? {'Yes' if pinecone_key else 'NO'}")
print(f"🔑 Groq Key found?     {'Yes' if groq_key else 'NO'}")

# 2. Test Pinecone
if pinecone_key:
    try:
        pc = Pinecone(api_key=pinecone_key)
        indexes = pc.list_indexes()
        print("✅ Pinecone Connection: SUCCESS!")
    except Exception as e:
        print(f"❌ Pinecone Error: {e}")

# 3. Test Groq
if groq_key:
    try:
        client = Groq(api_key=groq_key)
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": "Hello"}],
            model="llama-3.1-8b-instant",
        )
        print("✅ Groq Connection:     SUCCESS!")
    except Exception as e:
        print(f"❌ Groq Error: {e}")
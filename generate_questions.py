import json
import random

# 1. Load your history data
try:
    with open("history_data.json", "r", encoding="utf-8") as f:
        # handle the format if multiple lists were pasted
        raw_text = f.read().replace("][", ",")
        data = json.loads(raw_text)
except FileNotFoundError:
    print("❌ Error: history_data.json not found!")
    exit()

# Flatten list if needed
if isinstance(data, list) and len(data) > 0 and isinstance(data[0], list):
    flat_data = [item for sublist in data for item in sublist]
else:
    flat_data = data

print(f"📖 Reading {len(flat_data)} history topics...")

question_bank = []
q_id = 1

# 2. Generate Questions
for entry in flat_data:
    topic = entry.get('topic', 'Unknown Topic')
    section = entry.get('section', 'General History')
    tags = entry.get('tags', [])

    # Define a clean category for filtering later
    # We simplify the section names to make matching easier in the backend
    category = "general"
    sec_lower = section.lower()
    if "tribal" in sec_lower or "munda" in sec_lower:
        category = "tribals"
    elif "indigo" in sec_lower:
        category = "indigo"
    elif "1857" in sec_lower or "rebellion" in sec_lower:
        category = "1857_rebellion"
    elif "british" in sec_lower or "colonial" in sec_lower:
        category = "british"
    elif "mughal" in sec_lower:
        category = "mughals"

    # Type A: General Topic Question
    question_bank.append({
        "id": q_id,
        "category": category,
        "text": f"Tell me about {topic}."
    })
    q_id += 1

    # Type B: Context Question
    question_bank.append({
        "id": q_id,
        "category": category,
        "text": f"What happened during the {topic}?"
    })
    q_id += 1

    # Type C: Tag-based Specific Question (if tags exist)
    if tags:
        # Pick a random tag to make a smart question
        tag = tags[0]
        question_bank.append({
            "id": q_id,
            "category": category,
            "text": f"How is {tag} related to {topic}?"
        })
        q_id += 1

# 3. Save to File
with open("questions.json", "w", encoding="utf-8") as f:
    json.dump(question_bank, f, indent=2)

print(f"✅ Generated {len(question_bank)} questions!")
print(f"   Saved to 'questions.json'.")
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.environ['GROQ_API_KEY'])

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "user_context.md")
SHORT = os.path.join(BASE, "ai_context.md")

def notes_are_stale():
    if not os.path.exists(SHORT):
        return True
    return os.path.getmtime(RAW) > os.path.getmtime(SHORT)

def rebuild_short_notes():
    with open(RAW, "r", encoding="utf-8") as f:
        raw = f.read()
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "system", "content": """Condense the user's context notes into a short reference for an AI assistant that estimates task durations.
Rules:
- Keep every number, duration, quantity and deadline rule exactly as written.
- Keep every subject or category as its own section with its own heading.
- Keep each stated pattern (for example "many small experiments" or "few but large records").
- Remove only filler, repetition and explanation of why.
- Output only the condensed notes, with no introduction or commentary."""},
            {"role": "user", "content": raw},
        ],
    )

    condensed = response.choices[0].message.content

    if not condensed or not condensed.strip():
        raise ValueError("Condensed notes are empty")

    with open(SHORT, "w", encoding="utf-8") as f:
        f.write(condensed)
        

def get_short_notes():
    try:
        if notes_are_stale():
            rebuild_short_notes()
    except Exception as e:  # API down: use whatever short file already exists
        print(f"Error occurred: {e}")
          # API down: use whatever short file already exists
    if os.path.exists(SHORT):
        with open(SHORT, "r", encoding="utf-8") as f:
            return f.read()
    return ""


if __name__ == "__main__":
    print(get_short_notes())
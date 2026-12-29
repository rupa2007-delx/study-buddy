import json
from brain import ask_ai


def make_quiz(text, n=5):
    prompt = f"""You are a friendly study buddy. Using ONLY the notes below, write {n} multiple-choice questions.
Reply with ONLY a JSON list, no extra words and no backticks. Each item must look like:
{{"question": "...", "options": ["A", "B", "C", "D"], "answer": 0, "explanation": "..."}}
"answer" is the number (0 to 3) of the correct option.

NOTES:
{text[:15000]}"""
    raw = ask_ai(prompt).strip()
    raw = raw.replace("```json", "").replace("```", "").strip()
    return json.loads(raw)
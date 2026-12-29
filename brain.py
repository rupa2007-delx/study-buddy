import os
import time
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# The robot tries these brains in order
MODELS = ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite"]


def ask_ai(prompt):
    last_error = None
    for model in MODELS:
        for attempt in range(3):
            try:
                response = client.models.generate_content(model=model, contents=prompt)
                return response.text
            except Exception as e:
                last_error = e
                busy = "503" in str(e) or "UNAVAILABLE" in str(e) or "429" in str(e)
                if not busy:
                    raise
                time.sleep(2 * (attempt + 1))
    raise last_error
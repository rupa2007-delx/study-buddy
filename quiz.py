
import os
import json
import re
import random
from collections import Counter
from openai import OpenAI

LAST_QUIZ_MODE = "offline"

STOPWORDS = {
    "about", "above", "after", "again", "against", "also",
    "among", "because", "before", "being", "below", "between",
    "both", "could", "does", "doing", "during", "each",
    "from", "further", "have", "having", "here", "into",
    "itself", "more", "most", "other", "over", "same",
    "should", "some", "such", "than", "that", "their",
    "them", "then", "there", "these", "they", "this",
    "those", "through", "under", "until", "very", "were",
    "what", "when", "where", "which", "while", "will",
    "with", "would", "your", "also", "been", "being",
    "the", "and", "for", "are", "was", "has", "had",
    "not", "but", "can", "its", "you", "our", "one",
    "two", "all", "any", "use", "used", "using"
}


def make_offline_quiz(text):
    """Generate a basic vocabulary quiz without an AI API."""

    if not text or not text.strip():
        raise ValueError("No readable study material found.")

    # Clean document text
    text = re.sub(r"\s+", " ", text).strip()

    # Split into sentences
    sentences = re.split(r"(?<=[.!?])\s+", text)

    sentences = [
        s.strip()
        for s in sentences
        if 10 <= len(s.split()) <= 45
    ]

    # Find useful words
    words = re.findall(r"\b[a-zA-Z]{5,}\b", text.lower())

    frequency = Counter(
        word for word in words
        if word not in STOPWORDS
    )

    candidates = [
        word for word, count in frequency.most_common(100)
        if count >= 1
    ]

    if len(candidates) < 5:
        raise ValueError(
            "Not enough readable content to generate an offline quiz."
        )

    questions = []
    used_sentences = set()

    # Select words and create fill-in-the-blank questions
    for answer in candidates:

        selected_sentence = None
        selected_index = None

        for i, sentence in enumerate(sentences):

            if i in used_sentences:
                continue

            matches = re.findall(
                rf"\b{re.escape(answer)}\b",
                sentence,
                re.IGNORECASE
            )

            if len(matches) == 1:
                selected_sentence = sentence
                selected_index = i
                break

        if selected_sentence is None:
            continue

        # Hide the correct word
        blank_sentence = re.sub(
            rf"\b{re.escape(answer)}\b",
            "________",
            selected_sentence,
            count=1,
            flags=re.IGNORECASE
        )

        # Select three distractors not appearing in the sentence
        distractors = [
            word for word in candidates
            if word != answer
            and not re.search(
                rf"\b{re.escape(word)}\b",
                selected_sentence,
                re.IGNORECASE
            )
        ][:3]

        if len(distractors) < 3:
            continue

        options = [answer] + distractors
        random.shuffle(options)

        questions.append({
            "question": (
                "Which word best completes this statement "
                "from your coursework?\n\n"
                + blank_sentence
            ),
            "options": options,
            "answer": options.index(answer),
            "explanation": (
                f"The correct word is '{answer}'. "
                "It appears in the original study material "
                "in this context."
            )
        })

        used_sentences.add(selected_index)

        if len(questions) == 5:
            break

    if not questions:
        raise ValueError(
            "Could not create questions from this document. "
            "Try uploading a document with more readable text."
        )

    return questions


def make_ai_quiz(text):
    """Generate questions using OpenAI."""

    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY")
    )

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": """
Generate exactly 5 multiple-choice questions
from the supplied study material.

Return valid JSON in this format:

{
  "questions": [
    {
      "question": "Question?",
      "options": ["A", "B", "C", "D"],
      "answer": 0,
      "explanation": "Explanation"
    }
  ]
}

The answer is the zero-based correct option index.
Return JSON only.
"""
            },
            {
                "role": "user",
                "content": text[:12000]
            }
        ],
        response_format={"type": "json_object"},
        temperature=0.5,
        max_tokens=3000
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError("AI returned an empty response.")

    data = json.loads(content)
    questions = data.get("questions", [])

    if len(questions) != 5:
        raise ValueError("AI did not generate five questions.")

    for q in questions:
        if (
            not isinstance(q, dict)
            or not isinstance(q.get("question"), str)
            or not isinstance(q.get("options"), list)
            or len(q["options"]) != 4
            or isinstance(q.get("answer"), bool)
            or not isinstance(q.get("answer"), int)
            or not 0 <= q["answer"] < 4
            or not isinstance(q.get("explanation"), str)
        ):
            raise ValueError("Invalid AI quiz format.")

    return questions


def make_quiz(text):
    """
    Try AI first.
    Automatically switch to offline mode if AI is unavailable.
    """

    global LAST_QUIZ_MODE

    api_key = os.getenv("OPENAI_API_KEY")

    if api_key:
        try:
            questions = make_ai_quiz(text)
            LAST_QUIZ_MODE = "AI"
            return questions

        except Exception as e:
            print(f"AI quiz unavailable: {e}")
            print("Switching to offline quiz generation...")

    # Free offline fallback
    questions = make_offline_quiz(text)

    LAST_QUIZ_MODE = "Offline"

    return questions


def get_quiz_mode():
    return LAST_QUIZ_MODE

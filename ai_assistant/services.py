"""
Thin wrapper around the Google Gemini API (Generative Language API).

Why plain `requests` instead of the official `google-generativeai` SDK?
The course requires independent research into AI integration, and a couple
of raw HTTP calls are easier to explain in a viva than a heavy SDK. Swapping
providers later only means changing the two functions below.

Docs: https://ai.google.dev/api/generate-content
Get a free API key at: https://aistudio.google.com/app/apikey
"""

import requests
from django.conf import settings

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"


class AIServiceError(Exception):
    """Raised whenever the AI provider can't be reached or returns an error."""
    pass


def _call_gemini(contents, system_instruction=None):
    """
    Low-level call to Gemini's generateContent endpoint.
    `contents` must already be a list of {"role": ..., "parts": [{"text": ...}]} dicts.
    """
    api_key = getattr(settings, "AI_API_KEY", "")
    if not api_key:
        raise AIServiceError(
            "AI_API_KEY is not set. Add it to your .env file "
            "(get a free key at https://aistudio.google.com/app/apikey)."
        )

    model = getattr(settings, "AI_MODEL_NAME", "gemini-2.5-flash")
    url = f"{GEMINI_BASE_URL}/{model}:generateContent"

    payload = {"contents": contents}
    if system_instruction:
        payload["system_instruction"] = {"parts": [{"text": system_instruction}]}

    try:
        response = requests.post(
            url,
            headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
            json=payload,
            timeout=30,
        )
        response.raise_for_status()
    except requests.exceptions.RequestException as exc:
        raise AIServiceError(f"Could not reach the AI service: {exc}") from exc

    data = response.json()
    try:
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (KeyError, IndexError):
        raise AIServiceError("The AI service returned an unexpected response format.")


def summarize_text(text, max_points=5):
    """Summarize a note's content into a short, student-friendly summary."""
    system_instruction = (
        "You are a study assistant. Summarize the student's note clearly and concisely. "
        f"Use at most {max_points} short bullet points covering only the key ideas. "
        "Do not add information that isn't in the note."
    )
    contents = [{"role": "user", "parts": [{"text": text}]}]
    return _call_gemini(contents, system_instruction=system_instruction)


def chat_reply(history, new_message):
    """
    Get the assistant's reply for a chat conversation.
    `history` is a list of ChatMessage-like objects with .role and .content,
    ordered oldest -> newest.
    """
    system_instruction = (
        "You are the AI Study Assistant inside a student productivity app. "
        "Be helpful, encouraging, and concise. You can help with study planning, "
        "explaining concepts, and answering questions about the student's coursework."
    )
    contents = []
    for msg in history:
        role = "model" if msg.role == "assistant" else "user"
        contents.append({"role": role, "parts": [{"text": msg.content}]})
    contents.append({"role": "user", "parts": [{"text": new_message}]})

    return _call_gemini(contents, system_instruction=system_instruction)

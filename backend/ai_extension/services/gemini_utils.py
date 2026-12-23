import json
import os
from google import genai


def _client():
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError("GEMINI_API_KEY is missing.")
    return genai.Client(api_key=key)


def generate_json(prompt: str) -> dict:
    """Run Gemini's synchronous SDK call and parse its JSON response."""
    client = _client()
    try:
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            contents=prompt,
            config={"response_mime_type": "application/json"}
        )
        text = response.text or "{}"
        # Defensive handling in case the provider wraps JSON in code fences.
        text = text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
        value = json.loads(text)
        if not isinstance(value, dict):
            raise ValueError("Gemini returned a non-object JSON response.")
        return value
    finally:
        client.close()

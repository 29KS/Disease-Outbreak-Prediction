
import os
from google import genai
from app.config.settings import GEMINI_API_KEY


def get_disease_recommendations(
    disease: str,
    symptoms: list[str]
):
    if not GEMINI_API_KEY:
        raise ValueError("Gemini API key is not configured")

    client = genai.Client(api_key=GEMINI_API_KEY)

    prompt = f"""
    You are a health education assistant.

    Predicted disease: {disease}
    Reported symptoms: {", ".join(symptoms)}

    Provide general health information in simple English with these sections:
    1. General precautions
    2. Self-care and hydration
    3. Warning signs that need urgent medical attention
    4. When to consult a doctor

    Important:
    - This is an ML prediction, not a confirmed diagnosis.
    - Do not prescribe medicines or dosages.
    - Do not claim that the recommendations can cure the disease.
    - If symptoms may indicate an emergency, advise urgent medical care.
    """

    response = client.models.generate_content(
       model="gemini-3.5-flash-lite",
        contents=prompt
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response")

    return {
        "disease": disease,
        "recommendations": response.text
    }

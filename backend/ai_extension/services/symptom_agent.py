import asyncio
from ai_extension.services.gemini_utils import generate_json


async def extract_symptoms(description: str, selected: list[str]) -> dict:
    """Extract only explicit symptom mentions; no disease model vocabulary is required."""
    prompt = f"""
You are a cautious clinical-language extraction assistant, not a diagnostician.
Extract information explicitly stated by the user. Do not infer diseases or add symptoms.
Selected symptom labels are also user-reported symptoms.
Return JSON with:
present_symptoms (array of concise strings),
absent_symptoms (array explicitly denied),
uncertain_symptoms (array user is unsure about),
duration (string or null),
severity (string or null),
notes (array of relevant non-diagnostic context).
Do not treat unmentioned symptoms as absent.
User description: {description}
Selected symptoms: {selected}
"""
    if not description.strip():
        return {
            "present_symptoms": list(selected), "absent_symptoms": [],
            "uncertain_symptoms": [], "duration": None, "severity": None,
            "notes": [], "extraction_source": "selected_symptoms"
        }
    raw = await asyncio.to_thread(generate_json, prompt)
    present = raw.get("present_symptoms") or []
    present = [str(x).strip() for x in present if str(x).strip()]
    present.extend(str(x).replace("_", " ") for x in selected if str(x).strip())
    return {
        "present_symptoms": list(dict.fromkeys(present)),
        "absent_symptoms": raw.get("absent_symptoms") or [],
        "uncertain_symptoms": raw.get("uncertain_symptoms") or [],
        "duration": raw.get("duration"),
        "severity": raw.get("severity"),
        "notes": raw.get("notes") or [],
        "extraction_source": "gemini"
    }

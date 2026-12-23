import asyncio
import json
from ai_extension.services.gemini_utils import generate_json


async def generate_differential(description: str, extracted: dict, language: str | None) -> dict:
    """Gemini independently proposes up to five symptom-based possibilities."""
    prompt = f"""
You are a cautious medical-information assistant for an academic prototype, not a clinician.
Assess only the user-reported symptom information below. Do not use or request any machine-learning classifier output.
Return JSON:
summary: concise overview in the requested language
possible_conditions: array of up to 5 objects with disease, why_it_appears,
supporting_symptoms (array), missing_or_uncertain_information (array),
symptom_match_score (integer 0-100, a qualitative model estimate, NOT a probability).
Do not force five conditions if evidence does not support five; return fewer and state uncertainty.
Do not invent symptoms, test results, prevalence, or diagnoses. Mention serious alternative causes only when justified.
Use language: {language or "same language as the user's description"}.
User description: {description}
Extracted user-reported information: {json.dumps(extracted, ensure_ascii=False)}
"""
    data = await asyncio.to_thread(generate_json, prompt)
    conditions = data.get("possible_conditions") or []
    clean = []
    for item in conditions[:5]:
        if not isinstance(item, dict) or not item.get("disease"):
            continue
        try: score = max(0, min(100, int(item.get("symptom_match_score", 0))))
        except (TypeError, ValueError): score = 0
        clean.append({
            "disease": str(item["disease"]),
            "why_it_appears": str(item.get("why_it_appears", "")),
            "supporting_symptoms": item.get("supporting_symptoms") or [],
            "missing_or_uncertain_information": item.get("missing_or_uncertain_information") or [],
            "symptom_match_score": score
        })
    return {"summary": str(data.get("summary", "")), "possible_conditions": clean}


async def create_assessment(
    description: str,
    extracted: dict,
    differential: dict,
    research: dict,
    weather: dict,
    news: dict,
    language: str | None
) -> dict:
    evidence = {
        "user_reported_symptoms": extracted,
        "Gemini_symptom_differential": differential,
        "PubMed_references_and_available_abstracts": (research.get("records") or [])[:8],
        "56_day_weather_context": {
            k: v for k, v in weather.items() if k != "daily"
        } | {"daily_sample": (weather.get("daily") or [])[-14:]},
        "regional_news_discovery": news.get("articles", [])[:8],
        "weather_status": weather.get("message"),
        "news_status": news.get("message")
    }
    prompt = f"""
You are a cautious health-information synthesis assistant for an academic prototype.
You are NOT a doctor. Do not diagnose, prescribe medicines/dosages, or promise a cure.
The Gemini symptom differential is the primary starting point. No ML classifier output is supplied
or may be inferred. Use retrieved research, weather and news only when genuinely relevant.
A PubMed abstract is not proof of a patient's disease. News articles are not verified outbreak surveillance.
Weather correlations are population-level context, not an individual diagnostic indicator.
Do not invent citations, study findings, local outbreaks, symptom facts or weather-disease links.
If there are fewer than five defensible conditions, return fewer than five.
Return JSON with:
summary: plain-language overview in requested language
most_supported_possibility: disease name or null
possible_conditions: array of up to 5 objects:
  disease, evidence_support_score (integer 0-100, qualitative non-calibrated evidence assessment),
  why_it_appears, supporting_symptoms (array), missing_or_uncertain_information (array),
  evidence_basis (array of concise strings naming the actual evidence used),
  evidence_limitations (string)
weather_assessment: concise relevance statement; explicitly say when no disease-specific relationship
  can be established from supplied evidence
outbreak_assessment: concise statement; distinguish media reports from verified surveillance
research_findings: array of objects with pmid, title, finding, limitation.
  Only use supplied PubMed records/abstracts; do not invent findings.
precautions: array of safe general measures
when_to_seek_care: include urgent red flags and advise clinician review for persistent/worsening symptoms
limitations: concise limitations
Use language: {language or "same language as the user's description"}.
User description: {description}
Evidence:
{json.dumps(evidence, ensure_ascii=False)}
"""
    data = await asyncio.to_thread(generate_json, prompt)
    conditions = []
    for item in (data.get("possible_conditions") or [])[:5]:
        if not isinstance(item, dict) or not item.get("disease"):
            continue
        try: score = max(0, min(100, int(item.get("evidence_support_score", 0))))
        except (TypeError, ValueError): score = 0
        conditions.append({
            "disease": str(item["disease"]),
            "evidence_support_score": score,
            "why_it_appears": str(item.get("why_it_appears", "")),
            "supporting_symptoms": item.get("supporting_symptoms") or [],
            "missing_or_uncertain_information": item.get("missing_or_uncertain_information") or [],
            "evidence_basis": item.get("evidence_basis") or [],
            "evidence_limitations": str(item.get("evidence_limitations", "Evidence is incomplete."))
        })
    normalized = {str(s).lower().replace(" ", "_") for s in extracted.get("present_symptoms", [])}
    urgent_flags = ("breathlessness", "shortness of breath", "chest pain",
                    "altered consciousness", "one-sided weakness", "seizure")
    urgent = any(flag in " ".join(normalized) for flag in urgent_flags)
    when = str(data.get("when_to_seek_care", "Consult a qualified healthcare professional."))
    if urgent:
        when = ("A reported symptom may require urgent assessment. Seek emergency medical care now, "
                "especially for severe, sudden or worsening breathing difficulty, chest pain, "
                "confusion, seizure or one-sided weakness. " + when)
    most = data.get("most_supported_possibility")
    if most and not any(c["disease"].lower() == str(most).lower() for c in conditions):
        most = None
    allowed_pmids = {str(r.get("pmid")) for r in (research.get("records") or []) if r.get("pmid")}
    verified_findings = []
    for finding in (data.get("research_findings") or []):
        if isinstance(finding, dict) and str(finding.get("pmid", "")) in allowed_pmids:
            verified_findings.append(finding)
    return {
        "summary": str(data.get("summary", "The available information is insufficient for an assessment.")),
        "most_supported_possibility": most,
        "possible_conditions": conditions,
        "weather_assessment": str(data.get("weather_assessment", weather.get("message", "Weather evidence unavailable."))),
        "outbreak_assessment": str(data.get("outbreak_assessment", news.get("message", "News evidence unavailable."))),
        "research_findings": verified_findings,
        "precautions": data.get("precautions") or [
            "Monitor symptoms and seek advice if they persist or worsen.",
            "Maintain hydration and rest as appropriate."
        ],
        "when_to_seek_care": when,
        "limitations": str(data.get("limitations", "This academic prototype is not a medical diagnosis.")),
        "score_note": "Evidence support scores are qualitative AI-generated assessments, not validated clinical scores or probabilities."
    }

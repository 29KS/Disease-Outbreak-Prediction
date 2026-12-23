"""Read-only adapter to the existing backend/app/services/disease_service.py.
This module is intentionally isolated: its output is never passed to Gemini
or used to rank the AI differential.
"""
from functools import lru_cache


@lru_cache(maxsize=1)
def _load_existing():
    from app.services import disease_service
    return disease_service


def model_status():
    try:
        service = _load_existing()
        return {"loaded": True,
                "symptom_count": len(service.symptom_encoder.classes_),
                "disease_count": len(service.disease_encoder.classes_)}
    except Exception as exc:
        return {"loaded": False, "error": type(exc).__name__}


def supported_symptoms():
    service = _load_existing()
    return sorted(str(s) for s in service.symptom_encoder.classes_)


def predict_top(symptoms: list[str], limit: int = 5):
    """Independent legacy-model statistics; never use this result in AI assessment."""
    service = _load_existing()
    valid = {str(s).strip().lower(): str(s) for s in service.symptom_encoder.classes_}
    canonical, unknown = [], []
    for symptom in symptoms:
        key = str(symptom).strip().lower().replace(" ", "_")
        if key in valid:
            canonical.append(valid[key])
        else:
            unknown.append(symptom)
    canonical = list(dict.fromkeys(canonical))
    if not canonical:
        return {"available": False, "predictions": [], "input_symptoms": [],
                "unmapped_symptoms": unknown,
                "score_note": "No extracted symptoms matched the legacy model vocabulary."}
    import pandas as pd
    encoded = service.symptom_encoder.transform([canonical])
    frame = pd.DataFrame(encoded, columns=service.symptom_encoder.classes_)
    probabilities = service.model.predict_proba(frame)[0]
    order = probabilities.argsort()[::-1][:limit]
    predictions = []
    for idx in order:
        class_index = int(service.model.classes_[idx])
        disease = service.disease_encoder.inverse_transform([class_index])[0]
        predictions.append({"disease": str(disease),
                            "model_score_percent": round(float(probabilities[idx]) * 100, 2)})
    return {"available": True, "predictions": predictions,
            "input_symptoms": canonical, "unmapped_symptoms": unknown,
            "score_note": "Legacy classifier scores are independent model statistics, not calibrated individual disease probabilities and do not affect the AI assessment."}

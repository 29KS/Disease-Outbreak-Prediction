
import joblib
import pandas as pd
from pathlib import Path

MODEL_DIR = Path(__file__).resolve().parent / "ml_models_logistic_regression"

model = joblib.load(MODEL_DIR / "disease_model.pkl")
symptom_encoder = joblib.load(MODEL_DIR / "symptom_encoder.pkl")
disease_encoder = joblib.load(MODEL_DIR / "disease_encoder.pkl")

print("Model:", type(model).__name__)
print("Symptom features:", len(symptom_encoder.classes_))
print("Disease classes:", len(disease_encoder.classes_))


# Test symptoms
symptoms = [
    "stomach_pain",
    "acidity",
    "ulcers_on_tongue",
    "vomiting",
    "cough",
    "chest_pain"
]

known_symptoms = set(symptom_encoder.classes_)

unknown = [s for s in symptoms if s not in known_symptoms]

if unknown:
    print("Unknown symptoms:", unknown)
else:
    X = pd.DataFrame(
        symptom_encoder.transform([symptoms]),
        columns=symptom_encoder.classes_
    )

    prediction = model.predict(X).astype(int)
    probabilities = model.predict_proba(X)

    disease = disease_encoder.inverse_transform(prediction)[0]
    confidence = probabilities[0].max() * 100

    print("\n========== PREDICTION ==========")
    print("Predicted disease:", disease)
    print("Confidence:", round(confidence, 2), "%")


import pandas as pd
import joblib

from pathlib import Path
from sklearn.preprocessing import MultiLabelBinarizer, LabelEncoder
from sklearn.linear_model import LogisticRegression


# ==========================================
# 1. PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR / "DiseaseAndSymptoms_symptom_only.csv"

MODEL_DIR = BASE_DIR / "ml_models_logistic_regression"
MODEL_DIR.mkdir(exist_ok=True)


# ==========================================
# 2. LOAD DATASET
# ==========================================

df = pd.read_csv(DATASET_PATH)

df.columns = df.columns.str.strip()

symptom_columns = [
    col for col in df.columns
    if col.startswith("Symptom_")
]

df["Disease"] = df["Disease"].astype(str).str.strip()


# ==========================================
# 3. CLEAN SYMPTOMS
# ==========================================

def clean_symptom(value):

    if pd.isna(value):
        return None

    value = str(value).strip().lower()
    value = value.replace(" ", "_").replace("-", "_")

    return value if value else None


# ==========================================
# 4. REMOVE DUPLICATE COMBINATIONS
# ==========================================

combination_data = {}

for _, row in df.iterrows():

    symptoms = []

    for col in symptom_columns:

        symptom = clean_symptom(row[col])

        if symptom:
            symptoms.append(symptom)

    symptoms = sorted(set(symptoms))

    if not symptoms:
        continue

    disease = row["Disease"]
    combination = tuple(symptoms)

    if combination in combination_data:

        if combination_data[combination] != disease:
            raise ValueError(
                f"Conflicting disease labels: {combination}"
            )

    else:
        combination_data[combination] = disease


X_data = list(combination_data.keys())
y_data = list(combination_data.values())

print("Original records:", len(df))
print("Unique combinations:", len(X_data))
print("Unique diseases:", len(set(y_data)))


# ==========================================
# 5. ENCODE SYMPTOMS
# ==========================================

symptom_encoder = MultiLabelBinarizer()

X = symptom_encoder.fit_transform(X_data)

X_df = pd.DataFrame(
    X,
    columns=symptom_encoder.classes_
)


# ==========================================
# 6. ENCODE DISEASES
# ==========================================

disease_encoder = LabelEncoder()

y = disease_encoder.fit_transform(y_data)


# ==========================================
# 7. TRAIN LOGISTIC REGRESSION
# ==========================================

model = LogisticRegression(
    max_iter=3000,
    class_weight="balanced",
    random_state=42
)

print("\nTraining Logistic Regression...")

model.fit(X_df, y)

print("Training completed successfully!")


# ==========================================
# 8. SAVE MODEL AND ENCODERS
# ==========================================

joblib.dump(
    model,
    MODEL_DIR / "disease_model.pkl"
)

joblib.dump(
    symptom_encoder,
    MODEL_DIR / "symptom_encoder.pkl"
)

joblib.dump(
    disease_encoder,
    MODEL_DIR / "disease_encoder.pkl"
)


# ==========================================
# 9. FINAL DETAILS
# ==========================================

print("\n========== MODEL DETAILS ==========")

print("Algorithm: Logistic Regression")
print("Training combinations:", len(X_data))
print("Symptom features:", len(symptom_encoder.classes_))
print("Disease classes:", len(disease_encoder.classes_))

print("\nModel files saved successfully!")

print("Saved location:", MODEL_DIR)

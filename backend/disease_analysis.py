
import pandas as pd
from pathlib import Path
from collections import Counter

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "DiseaseAndSymptoms.csv"

df = pd.read_csv(DATASET_PATH)

symptom_columns = [
    col for col in df.columns if col.startswith("Symptom_")
]

def clean_symptom(value):
    if pd.isna(value):
        return None

    value = str(value).strip().lower()
    value = value.replace(" ", "_").replace("-", "_")
    return value if value else None


df["Disease"] = df["Disease"].astype(str).str.strip()

for col in symptom_columns:
    df[col] = df[col].apply(clean_symptom)

print("\n========== DISEASE-WISE SYMPTOM ANALYSIS ==========")

for disease in sorted(df["Disease"].unique()):

    disease_data = df[df["Disease"] == disease]

    combinations = set()
    symptom_counter = Counter()

    for _, row in disease_data.iterrows():

        symptoms = set(
            row[col]
            for col in symptom_columns
            if pd.notna(row[col])
        )

        combinations.add(tuple(sorted(symptoms)))
        symptom_counter.update(symptoms)

    print("\nDisease:", disease)
    print("Total records:", len(disease_data))
    print("Unique combinations:", len(combinations))
    print("Most common symptoms:")

    for symptom, count in symptom_counter.most_common(10):
        percentage = count / len(disease_data) * 100
        print(f"  {symptom}: {count} records ({percentage:.1f}%)")

print("\n========== ANALYSIS COMPLETED ==========")

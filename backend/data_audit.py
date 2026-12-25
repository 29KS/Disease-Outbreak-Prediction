
import pandas as pd
from pathlib import Path

# ==================================================
# 1. LOAD DATASET
# ==================================================

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "DiseaseAndSymptoms.csv"

df = pd.read_csv(DATASET_PATH)

# Clean column names
df.columns = df.columns.str.strip()

symptom_columns = [
    col for col in df.columns if col.startswith("Symptom_")
]

print("\n========== ORIGINAL DATASET ==========")
print("Dataset shape:", df.shape)
print("Total records:", len(df))
print("Total diseases:", df["Disease"].nunique())
print("Symptom columns:", len(symptom_columns))


# ==================================================
# 2. CLEAN DISEASE AND SYMPTOM VALUES
# ==================================================

df["Disease"] = df["Disease"].astype("string").str.strip()


def clean_symptom(value):
    if pd.isna(value):
        return None

    value = str(value).strip().lower()
    value = value.replace(" ", "_").replace("-", "_")

    if value == "":
        return None

    return value


for col in symptom_columns:
    df[col] = df[col].apply(clean_symptom)

# Remove rows where disease is missing
missing_disease = df["Disease"].isna().sum()
print("\nRows with missing disease:", missing_disease)

df = df.dropna(subset=["Disease"]).copy()


# ==================================================
# 3. REMOVE REPEATED SYMPTOMS WITHIN EACH RECORD
# ==================================================

def remove_repeated_symptoms(row):
    symptoms = []
    seen = set()

    for symptom in row:
        if symptom is not None and symptom not in seen:
            symptoms.append(symptom)
            seen.add(symptom)

    return symptoms


cleaned_records = df[symptom_columns].apply(
    remove_repeated_symptoms,
    axis=1
)

for index, col in enumerate(symptom_columns):
    df[col] = cleaned_records.apply(
        lambda symptoms: symptoms[index]
        if index < len(symptoms) else None
    )


# ==================================================
# 4. DATASET MISSING VALUES AND DUPLICATES
# ==================================================

print("\n========== MISSING VALUES ==========")
print(df[symptom_columns].isnull().sum())

print("\n========== DUPLICATE RECORDS ==========")
print("Exact duplicate rows:", df.duplicated().sum())


# ==================================================
# 5. UNIQUE SYMPTOMS ANALYSIS
# ==================================================

all_symptoms = []

for col in symptom_columns:
    all_symptoms.extend(df[col].dropna().tolist())

unique_symptoms = sorted(set(all_symptoms))

print("\n========== UNIQUE SYMPTOMS ==========")
print("Total unique symptoms:", len(unique_symptoms))

print("\n========== ALL UNIQUE SYMPTOMS ==========")

for symptom in unique_symptoms:
    print(symptom)


# ==================================================
# 6. CHECK SUSPICIOUS / NON-SYMPTOM FEATURES
# ==================================================

non_symptom_features = [
    "extra_marital_contacts",
    "family_history",
    "history_of_alcohol_consumption",
    "receiving_blood_transfusion",
    "receiving_unsterile_injections"
]

print("\n========== NON-SYMPTOM FEATURE ANALYSIS ==========")

for feature in non_symptom_features:
    mask = df[symptom_columns].eq(feature).any(axis=1)

    print(f"\n{feature}: {mask.sum()} records")

    if mask.sum() > 0:
        print(df.loc[mask].groupby("Disease").size())


# ==================================================
# 7. CREATE SYMPTOM COMBINATION AND CHECK CONFLICTS
# ==================================================

def create_symptom_combination(row):
    symptoms = sorted(set(
        symptom for symptom in row if pd.notna(symptom)
    ))

    if not symptoms:
        return "<NO_SYMPTOMS>"

    return " | ".join(symptoms)


df["Symptom_Combination"] = df[symptom_columns].apply(
    create_symptom_combination,
    axis=1
)

conflicts = (
    df.groupby("Symptom_Combination")["Disease"]
    .nunique()
)

conflicting_combinations = conflicts[conflicts > 1]

print("\n========== ORIGINAL DATASET COMBINATION CHECK ==========")
print("Total unique combinations:", df["Symptom_Combination"].nunique())
print("Conflicting combinations:", len(conflicting_combinations))

if len(conflicting_combinations) > 0:
    print("\nConflicting combinations:")
    print(conflicting_combinations)


# ==================================================
# 8. DISEASE-WISE RECORD ANALYSIS
# ==================================================

print("\n========== DISEASE-WISE RECORDS ==========")
print(df["Disease"].value_counts().sort_index())

unique_per_disease = (
    df.groupby("Disease")["Symptom_Combination"]
    .nunique()
)

print("\n========== UNIQUE COMBINATIONS PER DISEASE ==========")
print(unique_per_disease)

print("\nMinimum unique combinations:", unique_per_disease.min())
print("Maximum unique combinations:", unique_per_disease.max())


# ==================================================
# 9. SAVE NORMALIZED CLEANED DATASET
# ==================================================

cleaned_df = df.drop(columns=["Symptom_Combination"])

cleaned_path = BASE_DIR / "DiseaseAndSymptoms_cleaned.csv"

cleaned_df.to_csv(cleaned_path, index=False)

print("\nCleaned dataset saved:", cleaned_path.name)


# ==================================================
# 10. CREATE SYMPTOM-ONLY DATASET
# ==================================================

symptom_only_df = cleaned_df.copy()

def remove_non_symptom_features(row):
    symptoms = []

    for symptom in row:
        if pd.notna(symptom) and symptom not in non_symptom_features:
            symptoms.append(symptom)

    return symptoms


symptom_only_records = symptom_only_df[symptom_columns].apply(
    remove_non_symptom_features,
    axis=1
)

# Repack remaining symptoms into columns
for index, col in enumerate(symptom_columns):
    symptom_only_df[col] = symptom_only_records.apply(
        lambda symptoms: symptoms[index]
        if index < len(symptoms) else None
    )


# ==================================================
# 11. CHECK SYMPTOM-ONLY DATASET
# ==================================================

symptom_only_df["Symptom_Combination"] = (
    symptom_only_df[symptom_columns].apply(
        create_symptom_combination,
        axis=1
    )
)

symptom_only_conflicts = (
    symptom_only_df.groupby("Symptom_Combination")["Disease"]
    .nunique()
)

symptom_only_conflicts = symptom_only_conflicts[
    symptom_only_conflicts > 1
]

print("\n========== SYMPTOM-ONLY DATASET ANALYSIS ==========")

print("Total records:", len(symptom_only_df))

print(
    "Unique symptom combinations:",
    symptom_only_df["Symptom_Combination"].nunique()
)

print(
    "Conflicting combinations:",
    len(symptom_only_conflicts)
)

print(
    "Exact duplicate rows:",
    symptom_only_df.drop(
        columns=["Symptom_Combination"]
    ).duplicated().sum()
)

symptom_only_symptoms = set()

for col in symptom_columns:
    symptom_only_symptoms.update(
        symptom_only_df[col].dropna().tolist()
    )

print(
    "Total unique symptoms after removal:",
    len(symptom_only_symptoms)
)

print("\nDisease-wise records:")
print(symptom_only_df["Disease"].value_counts().sort_index())

if len(symptom_only_conflicts) > 0:
    print("\nWARNING: Conflicting combinations found!")

    print(symptom_only_conflicts)

else:
    print("\nNo conflicting combinations found.")


# ==================================================
# 12. SAVE SYMPTOM-ONLY DATASET
# ==================================================

symptom_only_df = symptom_only_df.drop(
    columns=["Symptom_Combination"]
)

symptom_only_path = BASE_DIR / "DiseaseAndSymptoms_symptom_only.csv"

symptom_only_df.to_csv(symptom_only_path, index=False)

print("\nSymptom-only dataset saved:", symptom_only_path.name)

print("\n========== AUDIT COMPLETED ==========")


import pandas as pd
import numpy as np
from pathlib import Path

from sklearn.preprocessing import MultiLabelBinarizer, LabelEncoder, StandardScaler
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline

from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

from xgboost import XGBClassifier


# ==========================================
# 1. DATASET LOAD
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR / "DiseaseAndSymptoms_symptom_only.csv"

OUTPUT_DIR = BASE_DIR / "model_evaluation_results"
OUTPUT_DIR.mkdir(exist_ok=True)

df = pd.read_csv(DATASET_PATH)

print("Dataset loaded successfully!")
print("Original dataset shape:", df.shape)


# ==========================================
# 2. DATA CLEANING
# ==========================================

df.columns = df.columns.str.strip()

symptom_columns = [
    col for col in df.columns
    if col.startswith("Symptom_")
]

df["Disease"] = df["Disease"].astype(str).str.strip()


def clean_symptom(value):

    if pd.isna(value):
        return None

    value = str(value).strip().lower()
    value = value.replace(" ", "_").replace("-", "_")

    return value if value else None


# ==========================================
# 3. CREATE UNIQUE SYMPTOM COMBINATIONS
# ==========================================

combination_data = {}

all_symptoms = set()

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

    all_symptoms.update(symptoms)

    if combination in combination_data:

        if combination_data[combination] != disease:

            raise ValueError(
                f"Conflicting disease labels found for combination: {combination}"
            )

    else:
        combination_data[combination] = disease


# Convert unique combinations into lists

X_data = list(combination_data.keys())
y_data = list(combination_data.values())

print("\n========== DATASET AFTER DEDUPLICATION ==========")

print("Original records:", len(df))
print("Unique combinations:", len(X_data))
print("Unique diseases:", len(set(y_data)))
print("Total classes:", len(set(y_data)))


# ==========================================
# 4. ENCODE DISEASE LABELS
# ==========================================

label_encoder = LabelEncoder()

y = label_encoder.fit_transform(y_data)

class_counts = pd.Series(y_data).value_counts()

min_combinations = class_counts.min()

print("Minimum combinations per disease:", min_combinations)

if min_combinations < 4:

    raise ValueError(
        "Some diseases have fewer than 4 unique combinations. "
        "4-fold stratified evaluation is not suitable."
    )


# ==========================================
# 5. PREPARE SYMPTOM FEATURES
# ==========================================

all_symptoms = sorted(all_symptoms)

mlb = MultiLabelBinarizer(classes=all_symptoms)

X = mlb.fit_transform(X_data)

print("Total symptom features:", len(all_symptoms))
print("Feature matrix shape:", X.shape)


# ==========================================
# 6. DEFINE MACHINE LEARNING MODELS
# ==========================================

models = {

    "XGBoost": XGBClassifier(
        objective="multi:softprob",
        eval_metric="mlogloss",
        n_estimators=200,
        max_depth=6,
        learning_rate=0.1,
        random_state=42,
        n_jobs=-1
    ),

    "SVM": make_pipeline(
        StandardScaler(),
        SVC(
            kernel="rbf",
            C=1.0,
            gamma="scale"
        )
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced",
        n_jobs=-1
    ),

    "Decision Tree": DecisionTreeClassifier(
        random_state=42,
        class_weight="balanced"
    ),

    "KNN": make_pipeline(
        StandardScaler(),
        KNeighborsClassifier(
            n_neighbors=5,
            weights="distance"
        )
    ),

    "Logistic Regression": make_pipeline(
        StandardScaler(),
        LogisticRegression(
            max_iter=3000,
            class_weight="balanced",
            random_state=42
        )
    )

}


# ==========================================
# 7. 4-FOLD STRATIFIED CROSS VALIDATION
# ==========================================

cv = StratifiedKFold(
    n_splits=4,
    shuffle=True,
    random_state=42
)

results = []

all_class_labels = np.arange(len(label_encoder.classes_))

print("\n========== MODEL EVALUATION STARTED ==========")


# ==========================================
# 8. TRAIN AND EVALUATE EACH MODEL
# ==========================================

for model_name, model in models.items():

    print(f"\nEvaluating: {model_name}")

    y_true_all = []
    y_pred_all = []

    fold_number = 1

    for train_index, test_index in cv.split(X, y):

        X_train = X[train_index]
        X_test = X[test_index]

        y_train = y[train_index]
        y_test = y[test_index]

        model.fit(X_train, y_train)

        y_pred = model.predict(X_test)

        y_true_all.extend(y_test)
        y_pred_all.extend(y_pred)

        fold_accuracy = accuracy_score(y_test, y_pred)

        print(
            f"Fold {fold_number} Accuracy: "
            f"{fold_accuracy * 100:.2f}%"
        )

        fold_number += 1


    # ======================================
    # CALCULATE FINAL METRICS
    # ======================================

    accuracy = accuracy_score(
        y_true_all,
        y_pred_all
    )

    precision = precision_score(
        y_true_all,
        y_pred_all,
        average="macro",
        zero_division=0
    )

    recall = recall_score(
        y_true_all,
        y_pred_all,
        average="macro",
        zero_division=0
    )

    macro_f1 = f1_score(
        y_true_all,
        y_pred_all,
        average="macro",
        zero_division=0
    )

    weighted_f1 = f1_score(
        y_true_all,
        y_pred_all,
        average="weighted",
        zero_division=0
    )


    results.append({

        "Model": model_name,
        "Accuracy": accuracy * 100,
        "Precision": precision * 100,
        "Recall": recall * 100,
        "Macro_F1": macro_f1 * 100,
        "Weighted_F1": weighted_f1 * 100

    })


    # ======================================
    # SAVE CONFUSION MATRIX
    # ======================================

    cm = confusion_matrix(
        y_true_all,
        y_pred_all,
        labels=all_class_labels
    )

    cm_df = pd.DataFrame(
        cm,
        index=label_encoder.classes_,
        columns=label_encoder.classes_
    )

    safe_name = model_name.lower().replace(" ", "_")

    cm_path = OUTPUT_DIR / f"confusion_matrix_{safe_name}.csv"

    cm_df.to_csv(cm_path)


    # ======================================
    # SAVE CLASSIFICATION REPORT
    # ======================================

    report = classification_report(
        y_true_all,
        y_pred_all,
        labels=all_class_labels,
        target_names=label_encoder.classes_,
        output_dict=True,
        zero_division=0
    )

    report_df = pd.DataFrame(report).transpose()

    report_path = OUTPUT_DIR / f"classification_report_{safe_name}.csv"

    report_df.to_csv(report_path)


    print(f"{model_name} Accuracy: {accuracy * 100:.2f}%")
    print(f"{model_name} Macro F1: {macro_f1 * 100:.2f}%")


# ==========================================
# 9. MODEL COMPARISON
# ==========================================

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="Macro_F1",
    ascending=False
)

results_path = OUTPUT_DIR / "model_comparison_results.csv"

results_df.to_csv(results_path, index=False)


# ==========================================
# 10. FINAL RESULTS
# ==========================================

print("\n\n========== FINAL MODEL COMPARISON ==========")

print(
    results_df.to_string(
        index=False,
        float_format=lambda x: f"{x:.2f}"
    )
)

best_model = results_df.iloc[0]

print("\n========== BEST MODEL ==========")

print("Best Model:", best_model["Model"])
print("Accuracy:", round(best_model["Accuracy"], 2), "%")
print("Precision:", round(best_model["Precision"], 2), "%")
print("Recall:", round(best_model["Recall"], 2), "%")
print("Macro F1:", round(best_model["Macro_F1"], 2), "%")

print("\nAll evaluation files saved in:")
print(OUTPUT_DIR)

print("\nModel evaluation completed successfully!")

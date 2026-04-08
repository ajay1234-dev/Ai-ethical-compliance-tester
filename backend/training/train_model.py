import pandas as pd
import numpy as np
import os
import joblib
from collections import Counter

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.multioutput import MultiOutputClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, mean_absolute_error, r2_score, accuracy_score
from scipy.sparse import hstack, csr_matrix

# Determine paths
DATASET_PATH = "../../ai_ethics_dataset_2000.csv" if os.path.exists("../../ai_ethics_dataset_2000.csv") else "../ai_ethics_dataset_2000.csv"
if not os.path.exists(DATASET_PATH):
    DATASET_PATH = "E:/ethics/ethical-compliance-checker/ai_ethics_dataset_2000.csv"

model_dir = "../models" if not os.path.exists("E:/ethics/ethical-compliance-checker/backend/app") else "E:/ethics/ethical-compliance-checker/backend/models"
os.makedirs(model_dir, exist_ok=True)

# ==========================================
# 1. DATA LOADING & PREPROCESSING
# ==========================================
print("--- STAGE 1: Data Loading & Preprocessing ---")
print(f"Loading dataset from: {DATASET_PATH}")
df = pd.read_csv(DATASET_PATH)

# Safe Data Handling: Bools to Int
bool_cols = ["personal_data", "human_oversight", "bias_mitigation", "explainability"]
for col in bool_cols:
    if col in df.columns:
        df[col] = df[col].astype(int)

# Safe Data Handling: Handle missing descriptions
df['description'] = df['description'].fillna("")

print("Dataset loaded successfully.")

# Prepare Targets
print("Encoding target variables...")
le_risk = LabelEncoder()
y_risk = le_risk.fit_transform(df['risk_level'])
y_score = df['compliance_score']

flag_cols = [col for col in df.columns if col.startswith("flag_")]
y_flags = df[flag_cols]

# Class Balance Check
print("\nRisk Level Class Distribution:")
risk_counter = Counter(df['risk_level'])
for k, v in risk_counter.items():
    print(f" - {k}: {v} samples")
print()

# Prepare Structured Features
structured_cols = ["domain", "region", "data_sensitivity"] + bool_cols
X_structured = df[structured_cols]

print("One-hot encoding categorical features...")
X_encoded = pd.get_dummies(X_structured, columns=["domain", "region", "data_sensitivity"])
structured_feature_names = X_encoded.columns.tolist()

# Prepare Text Features (TF-IDF Vectorization)
print("Vectorizing descriptions (TF-IDF with bigrams)...")
tfidf = TfidfVectorizer(max_features=1000, ngram_range=(1, 2), stop_words='english')
X_text = tfidf.fit_transform(df['description'])
text_feature_names = tfidf.get_feature_names_out().tolist()

# Combine Features
X_encoded_sparse = csr_matrix(X_encoded.astype(float).values)
X_combined = hstack([X_encoded_sparse, X_text])
all_feature_names = structured_feature_names + text_feature_names

# Train/Test Split
print("Splitting dataset into train/test sets...")
X_train, X_test, y_risk_train, y_risk_test, y_score_train, y_score_test, y_flags_train, y_flags_test = train_test_split(
    X_combined, y_risk, y_score, y_flags, test_size=0.2, random_state=42
)

# ==========================================
# 2. MODEL TRAINING & CROSS-VALIDATION
# ==========================================
print("\n--- STAGE 2: Model Training ---")

# Risk Classification
print("Training Risk Classifier...")
risk_model = RandomForestClassifier(n_estimators=200, max_depth=15, random_state=42)

# Optional Cross-Validation
print("Running basic cross-validation for Risk Classifier (cv=3)...")
cv_scores = cross_val_score(risk_model, X_train, y_risk_train, cv=3)
print(f"CV Accuracy Scores: {cv_scores}")
print(f"Mean CV Accuracy: {cv_scores.mean():.4f}")

risk_model.fit(X_train, y_risk_train)

# Compliance Score Regression
print("\nTraining Compliance Score Regressor...")
score_model = RandomForestRegressor(n_estimators=200, max_depth=15, random_state=42)
score_model.fit(X_train, y_score_train)

# Ethical Flags Multilabel Classification
print("\nTraining Ethical Flags MultiOutputClassifier...")
base_classifier = RandomForestClassifier(n_estimators=200, max_depth=15, random_state=42)
flags_model = MultiOutputClassifier(base_classifier)
flags_model.fit(X_train, y_flags_train)


# ==========================================
# 3. EVALUATION METRICS
# ==========================================
print("\n--- STAGE 3: Evaluation metrics ---")

# Risk Model Eval
y_risk_pred = risk_model.predict(X_test)
print("Risk Classification Report:")
# Inverse transform for readable labels
print(classification_report(le_risk.inverse_transform(y_risk_test), le_risk.inverse_transform(y_risk_pred)))

# Score Model Eval
y_score_pred = score_model.predict(X_test)
mae = mean_absolute_error(y_score_test, y_score_pred)
r2 = r2_score(y_score_test, y_score_pred)
print("Compliance Score Regression Metrics:")
print(f" - MAE: {mae:.2f}")
print(f" - R2 Score: {r2:.4f}")

# Flags Model Eval
y_flags_pred = flags_model.predict(X_test)
flags_acc = accuracy_score(y_flags_test, y_flags_pred)
print("\nEthical Flags Metrics:")
print(f" - Exact Match Accuracy: {flags_acc:.4f}\n")


# ==========================================
# 4. CONFIDENCE SCORE DEMONSTRATION
# ==========================================
print("--- STAGE 4: Confidence Score Demonstration ---")
sample_idx = 0
sample_X = X_test[sample_idx]
sample_true_label = le_risk.inverse_transform([y_risk_test[sample_idx]])[0]

# Compute probabilities
proba = risk_model.predict_proba(sample_X)
predicted_class_idx = np.argmax(proba)
predicted_label = le_risk.inverse_transform([predicted_class_idx])[0]
confidence_score = proba[0][predicted_class_idx]

print(f"Sample true risk: {sample_true_label}")
print(f"Sample predicted risk: {predicted_label}")
print(f"Prediction probability distribution:\n {dict(zip(le_risk.classes_, proba[0]))}")
print(f"Computed Confidence Score (max proba): {confidence_score:.4f}\n")


# ==========================================
# 5. FEATURE IMPORTANCE
# ==========================================
print("--- STAGE 5: Feature Importances (Top 10) ---")
importances = risk_model.feature_importances_
feature_importance_map = {}
for i, imp in enumerate(importances):
    feature_importance_map[all_feature_names[i]] = imp

# Sort features
sorted_features = sorted(feature_importance_map.items(), key=lambda x: x[1], reverse=True)
for i in range(min(10, len(sorted_features))):
    print(f"{i+1}. {sorted_features[i][0]} (Importance: {sorted_features[i][1]:.4f})")


# ==========================================
# 6. SAVE ARTIFACTS
# ==========================================
print("\n--- STAGE 6: Saving Artifacts ---")
joblib.dump(risk_model, os.path.join(model_dir, "risk_model.pkl"))
joblib.dump(score_model, os.path.join(model_dir, "score_model.pkl"))
joblib.dump(flags_model, os.path.join(model_dir, "flags_model.pkl"))
joblib.dump(tfidf, os.path.join(model_dir, "tfidf_vectorizer.pkl"))
joblib.dump(le_risk, os.path.join(model_dir, "label_encoder.pkl"))
joblib.dump(structured_feature_names, os.path.join(model_dir, "feature_columns.pkl"))
joblib.dump(flag_cols, os.path.join(model_dir, "flag_columns.pkl"))

print(f"\nAll artifacts successfully saved to: {model_dir}/")
print("Training Pipeline Complete!")

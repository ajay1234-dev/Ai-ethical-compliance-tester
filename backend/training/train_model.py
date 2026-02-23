import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib
import os


# Determine the correct relative path for the dataset depending on where the script is executed
dataset_path = "ai_ethics_synthetic_dataset.csv" if os.path.exists("ai_ethics_synthetic_dataset.csv") else "training/ai_ethics_synthetic_dataset.csv"

print("Loading dataset...")
df = pd.read_csv(dataset_path)

# Ensure models directory exists correctly relative to run location
model_dir = "../models" if os.path.exists("ai_ethics_synthetic_dataset.csv") else "models"
os.makedirs(model_dir, exist_ok=True)


# Ensure all boolean fields are consistently numerical
bool_cols = ["personal_data", "human_oversight", "bias_mitigation", "explainability"]
for col in bool_cols:
    df[col] = df[col].astype(int)

print("Encoding target variable (risk_level)...")
le = LabelEncoder()
df['risk_level_encoded'] = le.fit_transform(df['risk_level'])

# Separating features & target
X = df.drop(columns=['risk_level', 'risk_level_encoded'])
y = df['risk_level_encoded']

print("One-hot encoding categorical features...")
X_encoded = pd.get_dummies(X, columns=["domain", "region", "data_sensitivity"])

feature_columns = X_encoded.columns.tolist()

print(f"Splitting dataset... (80/20)")
X_train, X_test, y_train, y_test = train_test_split(X_encoded, y, test_size=0.2, random_state=42)

print("Training RandomForestClassifier...")
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Accuracy
acc = model.score(X_test, y_test)
print(f"Model trained successfully. Accuracy on test split: {acc:.4f}")

# Save artifacts
print(f"Saving artifacts to {model_dir}/...")
joblib.dump(model, os.path.join(model_dir, "risk_model.pkl"))
joblib.dump(le, os.path.join(model_dir, "label_encoder.pkl"))
joblib.dump(feature_columns, os.path.join(model_dir, "feature_columns.pkl"))

print("Training complete. Artifacts saved!")

import os
import joblib
import pandas as pd
import numpy as np
import logging
from scipy.sparse import hstack, csr_matrix

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "..", "models")
RISK_MODEL_PATH = os.path.join(MODEL_DIR, "risk_model.pkl")
SCORE_MODEL_PATH = os.path.join(MODEL_DIR, "score_model.pkl")
FLAGS_MODEL_PATH = os.path.join(MODEL_DIR, "flags_model.pkl")
TFIDF_PATH = os.path.join(MODEL_DIR, "tfidf_vectorizer.pkl")
LE_PATH = os.path.join(MODEL_DIR, "label_encoder.pkl")
FEATURES_PATH = os.path.join(MODEL_DIR, "feature_columns.pkl")
FLAG_COLS_PATH = os.path.join(MODEL_DIR, "flag_columns.pkl")

risk_model, score_model, flags_model = None, None, None
tfidf, le, feature_columns, flag_columns = None, None, None, None

try:
    risk_model = joblib.load(RISK_MODEL_PATH)
    score_model = joblib.load(SCORE_MODEL_PATH)
    flags_model = joblib.load(FLAGS_MODEL_PATH)
    tfidf = joblib.load(TFIDF_PATH)
    le = joblib.load(LE_PATH)
    feature_columns = joblib.load(FEATURES_PATH)
    flag_columns = joblib.load(FLAG_COLS_PATH)
    logger.info("ALL ML MODELS AND ARTIFACTS LOADED SUCCESSFULLY")
except Exception as e:
    logger.error(f"Error loading model artifacts: {e}")

def predict_all(data: dict) -> dict:
    if None in (risk_model, score_model, flags_model, tfidf, le, feature_columns, flag_columns):
        return {
            "predicted_risk": "Error: Models Not Loaded",
            "confidence": None,
            "compliance_score": 0,
            "ethical_flags": [],
            "top_risk_factors": []
        }
    
    try:
        input_df = pd.DataFrame([data])
        
        # Format bools
        bool_cols = ["personal_data", "human_oversight", "bias_mitigation", "explainability"]
        for col in bool_cols:
            if col in input_df:
                input_df[col] = input_df[col].astype(int)
        
        # Fill missing description
        if 'description' not in input_df.columns:
            input_df['description'] = ''
        input_df['description'] = input_df['description'].fillna('')

        # Encode structured features
        input_encoded = pd.get_dummies(input_df, columns=["domain", "region", "data_sensitivity"])
        
        for col in feature_columns:
            if col not in input_encoded.columns:
                input_encoded[col] = 0
                
        input_encoded = input_encoded[feature_columns]
        X_encoded_sparse = csr_matrix(input_encoded.astype(float).values)
        
        # TF-IDF
        X_text = tfidf.transform(input_df['description'])
        
        # Combine
        X_combined = hstack([X_encoded_sparse, X_text])
        
        # Predict Risk
        risk_pred = risk_model.predict(X_combined)
        risk_level = le.inverse_transform(risk_pred)[0]
        
        # Risk confidence
        proba = risk_model.predict_proba(X_combined)
        predicted_class_idx = np.argmax(proba)
        confidence_score = round(float(proba[0][predicted_class_idx]), 4)
        
        # Predict Score
        score_pred = score_model.predict(X_combined)[0]
        compliance_score = int(round(score_pred))
        
        # Predict Flags
        flags_pred = flags_model.predict(X_combined)[0]
        active_flags = []
        for i, val in enumerate(flags_pred):
            if val == 1:
                flag_name = flag_columns[i].replace("flag_", "").replace("_", " ").title()
                active_flags.append(f"{flag_name} Risk")

        # Top features
        importances = risk_model.feature_importances_
        text_feature_names = tfidf.get_feature_names_out().tolist()
        all_features = feature_columns + text_feature_names
        
        feature_scores = [{"feature": f, "importance": round(float(importances[i]), 3)} for i, f in enumerate(all_features)]
        feature_scores.sort(key=lambda x: x["importance"], reverse=True)
        top_risk_factors = feature_scores[:5]
        
        return {
            "predicted_risk": risk_level,
            "confidence": confidence_score,
            "compliance_score": compliance_score,
            "ethical_flags": active_flags,
            "top_risk_factors": top_risk_factors
        }
        
    except Exception as e:
        logger.error(f"Prediction Error: {e}")
        return {
            "predicted_risk": "Error: Prediction Failed",
            "confidence": None,
            "compliance_score": 0,
            "ethical_flags": [],
            "top_risk_factors": []
        }

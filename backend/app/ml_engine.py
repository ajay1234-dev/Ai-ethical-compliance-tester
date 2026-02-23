import os
import joblib
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_PATH = "models/risk_model.pkl"
LE_PATH = "models/label_encoder.pkl"
FEATURES_PATH = "models/feature_columns.pkl"

# Load models on startup
model = None
le = None
feature_columns = None

if os.path.exists(MODEL_PATH) and os.path.exists(LE_PATH) and os.path.exists(FEATURES_PATH):
    try:
        model = joblib.load(MODEL_PATH)
        le = joblib.load(LE_PATH)
        feature_columns = joblib.load(FEATURES_PATH)
        logger.info("ML MODEL LOADED SUCCESSFULLY")
    except Exception as e:
        logger.error(f"Error loading model artifacts: {e}")
else:
    logger.warning("ML model artifacts not found. Predict risk will fail if not trained.")

def predict_risk(data: dict) -> dict:
    logger.info("ML PREDICTION EXECUTED")
    
    if model is None or le is None or feature_columns is None:
        return {
            "predicted_risk": "Error: Model Not Found",
            "confidence": None,
            "top_risk_factors": []
        }
        
    try:
        # Prepare input data for prediction
        input_df = pd.DataFrame([data])
        
        # Format booleans as ints
        bool_cols = ["personal_data", "human_oversight", "bias_mitigation", "explainability"]
        for col in bool_cols:
            if col in input_df:
                input_df[col] = input_df[col].astype(int)
        
        # One-hot encode the categorical values natively
        input_encoded = pd.get_dummies(input_df, columns=["domain", "region", "data_sensitivity"])
        
        # Align features with training columns
        # Adding missing categorical columns safely initialized to 0
        for col in feature_columns:
            if col not in input_encoded.columns:
                input_encoded[col] = 0
        
        # Filter and order exactly as during training
        input_encoded = input_encoded[feature_columns]
        
        # Make prediction
        prediction = model.predict(input_encoded)
        risk_level = le.inverse_transform(prediction)[0]
        
        # Optional confidence score
        confidence_score = round(float(max(model.predict_proba(input_encoded)[0])), 2)

        # Feature importance Extraction
        importances = model.feature_importances_
        feature_scores = []
        for i, col in enumerate(feature_columns):
            feature_scores.append({
                "feature": col,
                "importance": round(float(importances[i]), 3)
            })
        
        # Sort by highest importance and grab top 5
        feature_scores.sort(key=lambda x: x["importance"], reverse=True)
        top_risk_factors = feature_scores[:5]

        # Return exactly what API requires
        return {
            "predicted_risk": risk_level,
            "confidence": confidence_score,
            "top_risk_factors": top_risk_factors
        }
        
    except Exception as e:
        print(f"Error during ML prediction execution: {e}")
        return {
            "predicted_risk": "Error: Prediction Failed",
            "confidence": None,
            "top_risk_factors": []
        }

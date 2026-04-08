from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import EvaluationRequest, EvaluationResponse, InputSummary
from app.ml_engine import predict_all

app = FastAPI(title="Ethical Compliance Checker API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/evaluate", response_model=EvaluationResponse)
@app.post("/api/evaluate", response_model=EvaluationResponse)
def evaluate_application(request: EvaluationRequest):
    req_data = request.model_dump()
    
    # 1. Run ML Prediction
    ml_output = predict_all(req_data)
    
    risk_level = ml_output.get("predicted_risk", "High")
    compliance_score = ml_output.get("compliance_score", 50)
    confidence = ml_output.get("confidence")
    ethical_flags = ml_output.get("ethical_flags", [])
    top_risk_factors = ml_output.get("top_risk_factors", [])
    
    # Recommendations formatting
    recommendations = []
    if "Fairness Risk" in ethical_flags:
        recommendations.append("Implement fairness metrics and bias mitigation techniques.")
    if "Privacy Risk" in ethical_flags:
        recommendations.append("Ensure strict personal data governance and data anonymization practices.")
    if "Transparency Risk" in ethical_flags:
        recommendations.append("Enhance model explainability so outputs can be interpreted by humans.")
    if "Accountability Risk" in ethical_flags:
        recommendations.append("Add a human-in-the-loop mechanism for critical system decisions.")
    if "Safety Risk" in ethical_flags:
        recommendations.append("Conduct rigorous safety testing, particularly for high-stakes domains.")
        
    if compliance_score < 60:
        recommendations.append("Consider re-architecting your ML model due to overall critical compliance shortfalls.")

    # Input Summary Mapping
    input_summary_data = InputSummary(
        domain=req_data.get("domain", "Unknown"),
        region=req_data.get("region", "global"),
        data_sensitivity=req_data.get("data_sensitivity", "low"),
        processes_personal_data=req_data.get("personal_data", False),
        human_oversight=req_data.get("human_oversight", False),
        bias_mitigation=req_data.get("bias_mitigation", False),
        explainability=req_data.get("explainability", False)
    )

    return EvaluationResponse(
        risk_level=risk_level,
        confidence=round(confidence * 100, 2) if confidence is not None else None,
        model_type="Fully ML-based Ethical Risk Predictor",
        compliance_score=compliance_score,
        ethical_flags=ethical_flags,
        recommendations=recommendations,
        top_risk_factors=top_risk_factors,
        input_summary=input_summary_data,
        score_breakdown={}
    )

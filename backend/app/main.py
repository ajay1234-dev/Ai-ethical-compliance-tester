from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import EvaluationRequest, EvaluationResponse
from app.ml_engine import predict_risk
from app.rule_engine import evaluate_rules

app = FastAPI(title="Ethical Compliance Checker API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/evaluate", response_model=EvaluationResponse)
def evaluate_application(request: EvaluationRequest):
    req_data = request.model_dump()
    
    # 1. Run ML Prediction
    ml_output = predict_risk(req_data)
    risk_level = ml_output.get("predicted_risk", "High")
    confidence = ml_output.get("confidence")
    top_risk_factors = ml_output.get("top_risk_factors", [])
    
    # 2. Run Rule Engine
    rule_output = evaluate_rules(req_data)
    rule_score = rule_output[0]
    violations = rule_output[1]
    
    # 3. Combine scores 
    risk_mapping = {"Minimal": 90, "Limited": 70, "High": 50, "Prohibited": 20}
    
    recommendations = []
    if "Error" in risk_level:
        final_score = rule_score  # Purely rely on Rule Engine
        risk_level = "High"       # Fall back to conservative high risk
        recommendations.append("System Warning: Machine Learning prediction engine offline. Assessment based entirely on deterministic rule frameworks.")
    else:
        ml_score = risk_mapping.get(risk_level, 50)
        final_score = (ml_score + rule_score) // 2
    
    # Adjust risk level if rules fail drastically
    if final_score < 40:
        risk_level = "Prohibited"
    elif final_score < 60 and risk_level in ["Minimal", "Limited"]:
        risk_level = "High"
        
    # Recommendations formatting
    if len(violations) > 0:
        recommendations.append("Review all structural violations heavily before deployment.")
    if final_score < 60:
        recommendations.append("Consider re-architecting your ML model with better explainability and bias checks.")
    if "EU AI Act Violation: Lack of human oversight in high-risk AI system." in violations:
        recommendations.append("Add a human-in-the-loop mechanism to your application.")

    return EvaluationResponse(
        risk_level=risk_level,
        confidence=confidence,
        model_version="RandomForest_v1",
        compliance_score=final_score,
        violations=violations,
        recommendations=recommendations,
        top_risk_factors=top_risk_factors
    )


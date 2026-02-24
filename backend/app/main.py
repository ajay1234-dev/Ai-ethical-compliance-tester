from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import EvaluationRequest, EvaluationResponse, InputSummary
from app.ml_engine import predict_risk
from app.rule_engine import evaluate_rules

app = FastAPI(title="Ethical Compliance Checker API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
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

    # 5. Score Breakdown Visualization
    breakdown = {}
    if req_data.get("human_oversight"): breakdown["Human Oversight Enabled"] = 20
    if req_data.get("bias_mitigation"): breakdown["Bias Mitigation Active"] = 20
    if req_data.get("explainability"): breakdown["Explainability Native"] = 20
    if not req_data.get("personal_data"): breakdown["No Personal Data Processing"] = 20
    if req_data.get("data_sensitivity") == "low": breakdown["Low Data Sensitivity"] = 10
    if req_data.get("region") == "eu" and rule_score >= 80: breakdown["High EU AI Act Alignment"] = 10
    
    # Scale breakdown cosmetically if it doesn't match final_score exactly (since ML weights heavily)
    current_breakdown_total = sum(breakdown.values())
    if current_breakdown_total > 0 and final_score > 0:
        scale_factor = final_score / current_breakdown_total
        breakdown = {k: int(v * scale_factor) for k, v in breakdown.items()}
        # Fix rounding error
        diff = final_score - sum(breakdown.values())
        if diff != 0 and breakdown:
            first_key = list(breakdown.keys())[0]
            breakdown[first_key] += diff
    elif final_score > 0:
        breakdown["Base Heuristic Score"] = final_score

    # 6. Input Summary Mapping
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
        confidence=confidence,
        model_version="RandomForest_v1",
        compliance_score=final_score,
        violations=violations,
        recommendations=recommendations,
        top_risk_factors=top_risk_factors,
        input_summary=input_summary_data,
        evaluation_method="Machine Learning (Random Forest) + Regulatory Rule Engine",
        score_breakdown=breakdown
    )


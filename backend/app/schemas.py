from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class EvaluationRequest(BaseModel):
    name: str
    domain: str
    region: str
    personal_data: bool
    human_oversight: bool
    bias_mitigation: bool
    explainability: bool
    data_sensitivity: str
    description: str

class InputSummary(BaseModel):
    domain: str
    region: str
    data_sensitivity: str
    processes_personal_data: bool
    human_oversight: bool
    bias_mitigation: bool
    explainability: bool

class EvaluationResponse(BaseModel):
    risk_level: str
    confidence: Optional[float] = None
    model_version: str
    compliance_score: int
    violations: List[str]
    recommendations: List[str]
    top_risk_factors: List[Dict[str, Any]] = []
    input_summary: InputSummary
    evaluation_method: str = "Machine Learning (Random Forest) + Regulatory Rule Engine"
    score_breakdown: Dict[str, int]

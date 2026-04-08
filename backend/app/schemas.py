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
    model_type: str = "Fully ML-based Ethical Risk Predictor"
    compliance_score: int
    ethical_flags: List[str]
    recommendations: List[str]
    top_risk_factors: List[Dict[str, Any]] = []
    input_summary: InputSummary
    score_breakdown: Dict[str, int] = {}

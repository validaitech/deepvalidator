from typing import Dict, Any, List, Optional
from pydantic import BaseModel

class DataValidationRequest(BaseModel):
    data: Dict[str, Any]
    schema_validation: bool = True
    quality_checks: bool = True
    drift_detection: bool = False
    schema_rules: Optional[Dict[str, Any]] = None
    quality_rules: Optional[Dict[str, Any]] = None
    reference_data: Optional[Dict[str, Any]] = None

class DataValidationResponse(BaseModel):
    validation_id: str
    overall_score: float
    results: Dict[str, Any]
    passed: bool

class ModelValidationRequest(BaseModel):
    input_text: str
    output_text: str
    validation_types: List[str]  # ["hallucination", "factual_consistency", "toxicity", "similarity"]
    context: Optional[str] = None
    reference_texts: Optional[List[str]] = None

class ModelValidationResponse(BaseModel):
    validation_id: str
    overall_score: float
    results: Dict[str, Any]
    passed: bool

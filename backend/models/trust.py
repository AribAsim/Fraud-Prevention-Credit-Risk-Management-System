from pydantic import BaseModel, Field, ConfigDict
from typing import List, Dict, Any
from datetime import datetime, timezone

class TrustScoreHistory(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str
    agency_id: str
    trust_score: float
    change: float
    reason: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    signals: Dict[str, Any] = Field(default_factory=dict)

class Decision(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str
    agency_id: str
    decision_type: str  # approve, monitor, review, freeze, expand
    confidence: float
    reasoning: str
    risk_drivers: List[str]
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    trust_score: float
    credit_utilization: float

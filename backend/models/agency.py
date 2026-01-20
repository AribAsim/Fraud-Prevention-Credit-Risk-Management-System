from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime, timezone

class Agency(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str
    name: str
    credit_limit: float
    credit_used: float = 0.0
    trust_score: float = 50.0  # Start at neutral
    status: str = "active"  # active, frozen, review
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    last_updated: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    total_bookings: int = 0
    total_cancellations: int = 0
    total_disputes: int = 0
    
class AgencyCreate(BaseModel):
    name: str
    credit_limit: float

from fastapi import APIRouter
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from models.agency import Agency
from models.booking import Booking
from engine.trust_engine import TrustEngine
from engine.decision_engine import DecisionEngine
from engine.explainability import ExplainabilityEngine
import sys
import os

# Add parent directory to path for db import
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import db

router = APIRouter(prefix="/simulate", tags=["simulation"])

class SimulationRequest(BaseModel):
    agency_id: str
    modified_bookings: Optional[int] = None
    modified_cancellations: Optional[int] = None
    modified_amount: Optional[float] = None
    simulate_spike: bool = False

@router.post("")
async def simulate_scenario(request: SimulationRequest):
    """Run what-if simulation with modified parameters"""
    
    # Get agency
    agency_doc = await db.agencies.find_one({"id": request.agency_id}, {"_id": 0})
    if not agency_doc:
        return {"error": "Agency not found"}
    
    if isinstance(agency_doc.get('created_at'), str):
        agency_doc['created_at'] = datetime.fromisoformat(agency_doc['created_at'])
    if isinstance(agency_doc.get('last_updated'), str):
        agency_doc['last_updated'] = datetime.fromisoformat(agency_doc['last_updated'])
    
    agency = Agency(**agency_doc)
    
    # Get actual bookings
    booking_docs = await db.bookings.find({"agency_id": request.agency_id}, {"_id": 0}).to_list(1000)
    for doc in booking_docs:
        if isinstance(doc.get('timestamp'), str):
            doc['timestamp'] = datetime.fromisoformat(doc['timestamp'])
    bookings = [Booking(**doc) for doc in booking_docs]
    
    # Create simulated scenario
    simulated_bookings = bookings.copy()
    simulated_agency = Agency(**agency.model_dump())
    
    # Apply modifications
    if request.modified_amount:
        # Add hypothetical booking
        simulated_agency.credit_used += request.modified_amount
    
    if request.modified_cancellations:
        # Simulate additional cancellations
        for i in range(request.modified_cancellations):
            if i < len(simulated_bookings):
                simulated_bookings[i].status = "cancelled"
    
    if request.simulate_spike:
        # Simulate booking velocity spike
        from datetime import timezone
        for _ in range(10):
            spike_booking = Booking(
                id=f"sim_{_}",
                agency_id=request.agency_id,
                booking_type="flight",
                amount=5000,
                status="confirmed",
                timestamp=datetime.now(timezone.utc)
            )
            simulated_bookings.append(spike_booking)
            simulated_agency.credit_used += 5000
    
    # Calculate current state
    current_trust = TrustEngine.calculate_trust_score(agency, bookings)
    current_decision = DecisionEngine.make_decision(
        trust_score=current_trust["trust_score"],
        credit_limit=agency.credit_limit,
        credit_used=agency.credit_used,
        signals=current_trust["signals"]
    )
    
    # Calculate simulated state
    simulated_trust = TrustEngine.calculate_trust_score(simulated_agency, simulated_bookings)
    simulated_decision = DecisionEngine.make_decision(
        trust_score=simulated_trust["trust_score"],
        credit_limit=simulated_agency.credit_limit,
        credit_used=simulated_agency.credit_used,
        signals=simulated_trust["signals"]
    )
    
    return {
        "current": {
            "trust_score": current_trust["trust_score"],
            "decision": current_decision["decision_type"],
            "utilization": current_decision["credit_utilization"],
            "signals": current_trust["signals"]
        },
        "simulated": {
            "trust_score": simulated_trust["trust_score"],
            "trust_change": simulated_trust["trust_score"] - current_trust["trust_score"],
            "decision": simulated_decision["decision_type"],
            "utilization": simulated_decision["credit_utilization"],
            "signals": simulated_trust["signals"]
        },
        "impact_analysis": {
            "trust_impact": simulated_trust["trust_score"] - current_trust["trust_score"],
            "decision_change": current_decision["decision_type"] != simulated_decision["decision_type"],
            "risk_change": simulated_trust["total_risk"] - current_trust["total_risk"]
        }
    }

from fastapi import APIRouter, HTTPException
from typing import List
from datetime import datetime
from models.agency import Agency, AgencyCreate
from models.booking import Booking
from models.trust import TrustScoreHistory, Decision
from engine.trust_engine import TrustEngine
from engine.decision_engine import DecisionEngine
from engine.explainability import ExplainabilityEngine
import uuid
import sys
import os

# Add parent directory to path for db import
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import db

router = APIRouter(prefix="/agency", tags=["agencies"])

@router.get("/list")
async def list_agencies():
    """Get all agencies with their current status"""
    agencies = await db.agencies.find({}, {"_id": 0}).to_list(1000)
    
    # Convert timestamps
    for agency in agencies:
        if isinstance(agency.get('created_at'), str):
            agency['created_at'] = datetime.fromisoformat(agency['created_at'])
        if isinstance(agency.get('last_updated'), str):
            agency['last_updated'] = datetime.fromisoformat(agency['last_updated'])
    
    return {"agencies": agencies, "count": len(agencies)}

@router.get("/{agency_id}/trust")
async def get_agency_trust(agency_id: str):
    """Get current trust score and history for an agency"""
    
    # Get agency
    agency_doc = await db.agencies.find_one({"id": agency_id}, {"_id": 0})
    if not agency_doc:
        raise HTTPException(status_code=404, detail="Agency not found")
    
    # Get trust history
    history_docs = await db.trust_history.find(
        {"agency_id": agency_id}, 
        {"_id": 0}
    ).sort("timestamp", -1).to_list(100)
    
    # Convert timestamps
    for doc in history_docs:
        if isinstance(doc.get('timestamp'), str):
            doc['timestamp'] = datetime.fromisoformat(doc['timestamp'])
    
    return {
        "agency": agency_doc,
        "current_trust_score": agency_doc.get("trust_score", 50),
        "history": history_docs
    }

@router.get("/{agency_id}/decisions")
async def get_agency_decisions(agency_id: str):
    """Get current decision for an agency"""
    
    # Get agency
    agency_doc = await db.agencies.find_one({"id": agency_id}, {"_id": 0})
    if not agency_doc:
        raise HTTPException(status_code=404, detail="Agency not found")
    
    if isinstance(agency_doc.get('created_at'), str):
        agency_doc['created_at'] = datetime.fromisoformat(agency_doc['created_at'])
    if isinstance(agency_doc.get('last_updated'), str):
        agency_doc['last_updated'] = datetime.fromisoformat(agency_doc['last_updated'])
    
    agency = Agency(**agency_doc)
    
    # Get bookings
    booking_docs = await db.bookings.find({"agency_id": agency_id}, {"_id": 0}).to_list(1000)
    for doc in booking_docs:
        if isinstance(doc.get('timestamp'), str):
            doc['timestamp'] = datetime.fromisoformat(doc['timestamp'])
    bookings = [Booking(**doc) for doc in booking_docs]
    
    # Calculate trust
    trust_result = TrustEngine.calculate_trust_score(agency, bookings)
    
    # Make decision
    decision_result = DecisionEngine.make_decision(
        trust_score=trust_result["trust_score"],
        credit_limit=agency.credit_limit,
        credit_used=agency.credit_used,
        signals=trust_result["signals"]
    )
    
    # Get explanation
    explanation = ExplainabilityEngine.explain_decision(
        decision_result,
        trust_result["signals"]
    )
    
    return {
        "agency": agency_doc,
        "decision": explanation,
        "signals": trust_result["signals"]
    }

@router.post("/create")
async def create_agency(agency_data: AgencyCreate):
    """Create a new agency"""
    agency = Agency(
        id=str(uuid.uuid4()),
        name=agency_data.name,
        credit_limit=agency_data.credit_limit
    )
    
    agency_doc = agency.model_dump()
    agency_doc['created_at'] = agency_doc['created_at'].isoformat()
    agency_doc['last_updated'] = agency_doc['last_updated'].isoformat()
    
    await db.agencies.insert_one(agency_doc)
    
    return {"agency": agency_doc, "status": "created"}

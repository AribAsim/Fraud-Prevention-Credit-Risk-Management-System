from fastapi import APIRouter, HTTPException
from typing import List
from datetime import datetime, timezone
import uuid
from models.booking import Booking, BookingEvent
from models.agency import Agency
from models.trust import TrustScoreHistory
from engine.trust_engine import TrustEngine
from engine.decision_engine import DecisionEngine
from engine.investigator import RiskInvestigator
from engine.explainability import ExplainabilityEngine
import sys
import os

# Add parent directory to path for db import
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from server import db

router = APIRouter(prefix="/events", tags=["events"])

@router.post("/booking")
async def create_booking_event(event: BookingEvent):
    """Process a new booking event and update trust/decisions"""
    
    # Get agency
    agency_doc = await db.agencies.find_one({"id": event.agency_id}, {"_id": 0})
    if not agency_doc:
        raise HTTPException(status_code=404, detail="Agency not found")
    
    # Convert timestamp strings to datetime
    if isinstance(agency_doc.get('created_at'), str):
        agency_doc['created_at'] = datetime.fromisoformat(agency_doc['created_at'])
    if isinstance(agency_doc.get('last_updated'), str):
        agency_doc['last_updated'] = datetime.fromisoformat(agency_doc['last_updated'])
    
    agency = Agency(**agency_doc)
    
    # Create booking record
    booking = Booking(
        id=str(uuid.uuid4()),
        agency_id=event.agency_id,
        booking_type=event.booking_type,
        amount=event.amount,
        status=event.status,
        timestamp=datetime.now(timezone.utc),
        device_id=event.device_id,
        geo_location=event.geo_location
    )
    
    booking_doc = booking.model_dump()
    booking_doc['timestamp'] = booking_doc['timestamp'].isoformat()
    await db.bookings.insert_one(booking_doc)
    
    # Update agency credit if booking is confirmed
    if event.status == "confirmed":
        new_credit_used = agency.credit_used + event.amount
        await db.agencies.update_one(
            {"id": event.agency_id},
            {
                "$set": {
                    "credit_used": new_credit_used,
                    "total_bookings": agency.total_bookings + 1,
                    "last_updated": datetime.now(timezone.utc).isoformat()
                }
            }
        )
        agency.credit_used = new_credit_used
        agency.total_bookings += 1
    elif event.status == "cancelled":
        await db.agencies.update_one(
            {"id": event.agency_id},
            {"$inc": {"total_cancellations": 1}}
        )
        agency.total_cancellations += 1
    elif event.status == "disputed":
        await db.agencies.update_one(
            {"id": event.agency_id},
            {"$inc": {"total_disputes": 1}}
        )
        agency.total_disputes += 1
    
    # Get all bookings for trust calculation
    booking_docs = await db.bookings.find({"agency_id": event.agency_id}, {"_id": 0}).to_list(1000)
    for doc in booking_docs:
        if isinstance(doc.get('timestamp'), str):
            doc['timestamp'] = datetime.fromisoformat(doc['timestamp'])
    bookings = [Booking(**doc) for doc in booking_docs]
    
    # Calculate new trust score
    trust_result = TrustEngine.calculate_trust_score(agency, bookings)
    new_trust_score = trust_result["trust_score"]
    
    # Update agency trust score
    await db.agencies.update_one(
        {"id": event.agency_id},
        {"$set": {"trust_score": new_trust_score}}
    )
    
    # Record trust history
    trust_history = TrustScoreHistory(
        id=str(uuid.uuid4()),
        agency_id=event.agency_id,
        trust_score=new_trust_score,
        change=trust_result["change"],
        reason=trust_result["reasoning"],
        timestamp=datetime.now(timezone.utc),
        signals=trust_result["signals"]
    )
    
    trust_doc = trust_history.model_dump()
    trust_doc['timestamp'] = trust_doc['timestamp'].isoformat()
    await db.trust_history.insert_one(trust_doc)
    
    # Make decision
    decision_result = DecisionEngine.make_decision(
        trust_score=new_trust_score,
        credit_limit=agency.credit_limit,
        credit_used=agency.credit_used,
        signals=trust_result["signals"],
        booking_amount=event.amount
    )
    
    # Risk Investigator Review
    # If the decision is ambiguous (Monitor/Review), the Investigator Agent simulates deep context analysis
    decision_result = RiskInvestigator.investigate(
        initial_decision=decision_result,
        agency_profile=agency,
        latest_booking=booking
    )
    
    # Get explanation
    explanation = ExplainabilityEngine.explain_decision(
        decision_result,
        trust_result["signals"]
    )
    
    return {
        "booking_id": booking.id,
        "trust_score": new_trust_score,
        "trust_change": trust_result["change"],
        "decision": explanation,
        "status": "processed"
    }

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime
from models.agency import Agency
from models.booking import Booking
from engine.trust_engine import TrustEngine
import uuid

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Connect to MongoDB
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

async def initialize_trust_scores():
    """Calculate initial trust scores for all agencies based on their bookings"""
    print("Initializing trust scores for all agencies...")
    
    # Get all agencies
    agencies = await db.agencies.find({}, {"_id": 0}).to_list(1000)
    
    print(f"Found {len(agencies)} agencies")
    
    for agency_doc in agencies:
        # Convert timestamps
        if isinstance(agency_doc.get('created_at'), str):
            agency_doc['created_at'] = datetime.fromisoformat(agency_doc['created_at'])
        if isinstance(agency_doc.get('last_updated'), str):
            agency_doc['last_updated'] = datetime.fromisoformat(agency_doc['last_updated'])
        
        agency = Agency(**agency_doc)
        
        # Get bookings for this agency
        booking_docs = await db.bookings.find({"agency_id": agency.id}, {"_id": 0}).to_list(1000)
        for doc in booking_docs:
            if isinstance(doc.get('timestamp'), str):
                doc['timestamp'] = datetime.fromisoformat(doc['timestamp'])
        bookings = [Booking(**doc) for doc in booking_docs]
        
        # Calculate trust score
        trust_result = TrustEngine.calculate_trust_score(agency, bookings)
        new_trust_score = trust_result["trust_score"]
        
        # Update agency trust score
        await db.agencies.update_one(
            {"id": agency.id},
            {"$set": {"trust_score": new_trust_score}}
        )
        
        # Create initial trust history entry
        trust_history = {
            "id": str(uuid.uuid4()),
            "agency_id": agency.id,
            "trust_score": new_trust_score,
            "change": new_trust_score - 50.0,  # Change from initial neutral
            "reason": "Initial trust score calculation based on historical behavior",
            "timestamp": datetime.utcnow().isoformat(),
            "signals": trust_result["signals"]
        }
        
        await db.trust_history.insert_one(trust_history)
        
        print(f"  {agency.name}: Trust = {new_trust_score:.1f} (change: {trust_result['change']:.2f})")
    
    print("\nTrust score initialization complete!")
    client.close()

if __name__ == "__main__":
    asyncio.run(initialize_trust_scores())

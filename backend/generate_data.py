import random
import uuid
from datetime import datetime, timedelta, timezone
from models.agency import Agency
from models.booking import Booking
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Connect to MongoDB
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Agency profiles
AGENCY_PROFILES = [
    {"risk_level": "low", "name_prefix": "Premium", "credit_range": (100000, 500000)},
    {"risk_level": "medium", "name_prefix": "Standard", "credit_range": (50000, 150000)},
    {"risk_level": "high", "name_prefix": "Startup", "credit_range": (20000, 80000)},
]

BOOKING_TYPES = ["flight", "hotel"]
LOCATIONS = ["New York", "London", "Dubai", "Singapore", "Mumbai", "Los Angeles", "Paris"]

def generate_agency(profile_type: str, index: int) -> Agency:
    """Generate a synthetic agency with specific risk profile"""
    profile = next(p for p in AGENCY_PROFILES if p["risk_level"] == profile_type)
    
    credit_limit = random.uniform(*profile["credit_range"])
    
    agency = Agency(
        id=str(uuid.uuid4()),
        name=f"{profile['name_prefix']} Travel Agency {index}",
        credit_limit=round(credit_limit, 2),
        trust_score=50.0,  # Start neutral
        created_at=datetime.now(timezone.utc) - timedelta(days=random.randint(30, 365))
    )
    
    return agency

def generate_bookings_for_agency(agency: Agency, profile_type: str) -> list:
    """Generate realistic booking patterns based on risk profile"""
    bookings = []
    
    if profile_type == "low":
        # Low risk: consistent, moderate volume, low cancellations
        num_bookings = random.randint(30, 60)
        cancellation_rate = 0.05
        dispute_rate = 0.01
        avg_amount = 8000
        amount_variance = 0.3
    elif profile_type == "medium":
        # Medium risk: variable volume, moderate cancellations
        num_bookings = random.randint(20, 40)
        cancellation_rate = 0.15
        dispute_rate = 0.03
        avg_amount = 5000
        amount_variance = 0.5
    else:  # high
        # High risk: erratic volume, high cancellations, disputes
        num_bookings = random.randint(15, 35)
        cancellation_rate = 0.30
        dispute_rate = 0.08
        avg_amount = 3000
        amount_variance = 0.8
    
    # Generate devices and locations
    num_devices = random.randint(1, min(3 if profile_type == "low" else 6, num_bookings))
    devices = [f"device_{uuid.uuid4().hex[:8]}" for _ in range(num_devices)]
    
    start_date = datetime.now(timezone.utc) - timedelta(days=90)
    
    for i in range(num_bookings):
        # Time distribution
        days_offset = random.randint(0, 90)
        hours_offset = random.randint(0, 23)
        timestamp = start_date + timedelta(days=days_offset, hours=hours_offset)
        
        # Amount with variance
        amount = max(500, avg_amount * (1 + random.uniform(-amount_variance, amount_variance)))
        
        # Status based on rates
        rand = random.random()
        if rand < dispute_rate:
            status = "disputed"
        elif rand < (dispute_rate + cancellation_rate):
            status = "cancelled"
        else:
            status = "confirmed"
        
        booking = Booking(
            id=str(uuid.uuid4()),
            agency_id=agency.id,
            booking_type=random.choice(BOOKING_TYPES),
            amount=round(amount, 2),
            status=status,
            timestamp=timestamp,
            device_id=random.choice(devices),
            geo_location=random.choice(LOCATIONS)
        )
        
        bookings.append(booking)
    
    # Add velocity spike for some high-risk agencies
    if profile_type == "high" and random.random() > 0.5:
        spike_date = datetime.now(timezone.utc) - timedelta(days=random.randint(1, 10))
        for _ in range(random.randint(5, 10)):
            spike_booking = Booking(
                id=str(uuid.uuid4()),
                agency_id=agency.id,
                booking_type=random.choice(BOOKING_TYPES),
                amount=round(random.uniform(4000, 8000), 2),
                status="confirmed",
                timestamp=spike_date + timedelta(hours=random.randint(0, 6)),
                device_id=random.choice(devices),
                geo_location=random.choice(LOCATIONS)
            )
            bookings.append(spike_booking)
    
    return sorted(bookings, key=lambda b: b.timestamp)

async def generate_and_populate_data():
    """Generate and populate database with synthetic data"""
    print("Generating synthetic data...")
    
    # Clear existing data
    await db.agencies.delete_many({})
    await db.bookings.delete_many({})
    await db.trust_history.delete_many({})
    
    all_agencies = []
    all_bookings = []
    
    # Generate agencies with different risk profiles
    # 40% low risk, 40% medium risk, 20% high risk
    num_agencies = 25
    low_risk_count = int(num_agencies * 0.4)
    medium_risk_count = int(num_agencies * 0.4)
    high_risk_count = num_agencies - low_risk_count - medium_risk_count
    
    print(f"Generating {num_agencies} agencies...")
    
    # Low risk agencies
    for i in range(low_risk_count):
        agency = generate_agency("low", i + 1)
        bookings = generate_bookings_for_agency(agency, "low")
        
        # Update agency stats
        agency.total_bookings = len([b for b in bookings if b.status == "confirmed"])
        agency.total_cancellations = len([b for b in bookings if b.status == "cancelled"])
        agency.total_disputes = len([b for b in bookings if b.status == "disputed"])
        agency.credit_used = sum(b.amount for b in bookings if b.status == "confirmed")
        
        all_agencies.append(agency)
        all_bookings.extend(bookings)
    
    # Medium risk agencies
    for i in range(medium_risk_count):
        agency = generate_agency("medium", i + 1)
        bookings = generate_bookings_for_agency(agency, "medium")
        
        agency.total_bookings = len([b for b in bookings if b.status == "confirmed"])
        agency.total_cancellations = len([b for b in bookings if b.status == "cancelled"])
        agency.total_disputes = len([b for b in bookings if b.status == "disputed"])
        agency.credit_used = sum(b.amount for b in bookings if b.status == "confirmed")
        
        all_agencies.append(agency)
        all_bookings.extend(bookings)
    
    # High risk agencies
    for i in range(high_risk_count):
        agency = generate_agency("high", i + 1)
        bookings = generate_bookings_for_agency(agency, "high")
        
        agency.total_bookings = len([b for b in bookings if b.status == "confirmed"])
        agency.total_cancellations = len([b for b in bookings if b.status == "cancelled"])
        agency.total_disputes = len([b for b in bookings if b.status == "disputed"])
        agency.credit_used = sum(b.amount for b in bookings if b.status == "confirmed")
        
        all_agencies.append(agency)
        all_bookings.extend(bookings)
    
    # Insert agencies
    print(f"Inserting {len(all_agencies)} agencies into database...")
    agency_docs = []
    for agency in all_agencies:
        doc = agency.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        doc['last_updated'] = doc['last_updated'].isoformat()
        agency_docs.append(doc)
    
    await db.agencies.insert_many(agency_docs)
    
    # Insert bookings
    print(f"Inserting {len(all_bookings)} bookings into database...")
    booking_docs = []
    for booking in all_bookings:
        doc = booking.model_dump()
        doc['timestamp'] = doc['timestamp'].isoformat()
        booking_docs.append(doc)
    
    await db.bookings.insert_many(booking_docs)
    
    print("\n=== Data Generation Complete ===")
    print(f"Total agencies: {len(all_agencies)}")
    print(f"  - Low risk: {low_risk_count}")
    print(f"  - Medium risk: {medium_risk_count}")
    print(f"  - High risk: {high_risk_count}")
    print(f"Total bookings: {len(all_bookings)}")
    print(f"  - Confirmed: {len([b for b in all_bookings if b.status == 'confirmed'])}")
    print(f"  - Cancelled: {len([b for b in all_bookings if b.status == 'cancelled'])}")
    print(f"  - Disputed: {len([b for b in all_bookings if b.status == 'disputed'])}")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(generate_and_populate_data())

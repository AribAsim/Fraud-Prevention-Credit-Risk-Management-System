from fastapi import FastAPI, APIRouter
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="Fraud Prevention & Credit Risk Management System")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Import and include API routers
from api.events import router as events_router
from api.agencies import router as agencies_router
from api.simulation import router as simulation_router

@api_router.get("/")
async def root():
    return {
        "message": "Fraud Prevention & Credit Risk Management System API",
        "version": "1.0.0",
        "endpoints": {
            "agencies": "/api/agency/list",
            "trust": "/api/agency/{id}/trust",
            "decisions": "/api/agency/{id}/decisions",
            "booking_event": "/api/events/booking",
            "simulation": "/api/simulate"
        }
    }

# Include all routers
app.include_router(api_router)
app.include_router(events_router, prefix="/api")
app.include_router(agencies_router, prefix="/api")
app.include_router(simulation_router, prefix="/api")

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
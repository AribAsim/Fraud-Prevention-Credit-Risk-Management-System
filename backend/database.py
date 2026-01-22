from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
# Assuming this file is in backend/ and .env is in backend/.env
env_path = Path(__file__).parent / '.env'
load_dotenv(env_path)

MONGO_URL = os.environ.get('MONGO_URL', "mongodb://localhost:27017")
DB_NAME = os.environ.get('DB_NAME', "test_database")

client = AsyncIOMotorClient(MONGO_URL)
db = client[DB_NAME]

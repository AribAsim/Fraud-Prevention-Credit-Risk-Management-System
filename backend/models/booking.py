from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime, timezone

class Booking(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str
    agency_id: str
    booking_type: str  # flight, hotel
    amount: float
    status: str  # confirmed, cancelled, disputed
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    device_id: Optional[str] = None
    geo_location: Optional[str] = None
    
class BookingEvent(BaseModel):
    agency_id: str
    booking_type: str
    amount: float
    status: str = "confirmed"
    device_id: Optional[str] = None
    geo_location: Optional[str] = None

from typing import List, Dict, Any
from datetime import datetime, timedelta, timezone
from models.booking import Booking

class VelocitySignal:
    """Detects abnormal booking velocity patterns"""
    
    @staticmethod
    def calculate(bookings: List[Booking], window_hours: int = 24) -> Dict[str, Any]:
        """Calculate booking velocity risk signal"""
        if not bookings:
            return {"risk_score": 0.0, "contribution": 0.0, "details": "No bookings"}
        
        now = datetime.now(timezone.utc)
        cutoff = now - timedelta(hours=window_hours)
        
        # Filter recent bookings
        recent_bookings = [
            b for b in bookings 
            if b.timestamp >= cutoff and b.status == "confirmed"
        ]
        
        recent_count = len(recent_bookings)
        recent_value = sum(b.amount for b in recent_bookings)
        
        # Calculate average booking patterns
        total_count = len([b for b in bookings if b.status == "confirmed"])
        if total_count == 0:
            return {"risk_score": 0.0, "contribution": 0.0, "details": "No confirmed bookings"}
        
        avg_value = sum(b.amount for b in bookings if b.status == "confirmed") / total_count
        
        # Risk scoring
        velocity_risk = 0.0
        details = []
        
        # High frequency in short window
        if recent_count > 10:
            velocity_risk += min((recent_count - 10) * 5, 30)
            details.append(f"High frequency: {recent_count} bookings in {window_hours}h")
        
        # Abnormally high value concentration
        if recent_value > avg_value * recent_count * 1.5:
            velocity_risk += 15
            details.append(f"Unusual value spike: ${recent_value:,.0f}")
        
        return {
            "risk_score": min(velocity_risk, 40),
            "contribution": min(velocity_risk, 40) / 100,
            "details": ", ".join(details) if details else "Normal velocity",
            "recent_count": recent_count,
            "recent_value": recent_value
        }

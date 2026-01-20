from typing import List, Dict, Any
from datetime import datetime, timedelta, timezone
from models.booking import Booking

class CancellationSignal:
    """Detects abnormal cancellation patterns"""
    
    @staticmethod
    def calculate(bookings: List[Booking]) -> Dict[str, Any]:
        """Calculate cancellation risk signal"""
        if not bookings:
            return {"risk_score": 0.0, "contribution": 0.0, "details": "No bookings"}
        
        total_bookings = len(bookings)
        cancelled_bookings = len([b for b in bookings if b.status == "cancelled"])
        disputed_bookings = len([b for b in bookings if b.status == "disputed"])
        
        if total_bookings == 0:
            return {"risk_score": 0.0, "contribution": 0.0, "details": "No bookings"}
        
        cancellation_rate = (cancelled_bookings / total_bookings) * 100
        dispute_rate = (disputed_bookings / total_bookings) * 100
        
        # Check recent pattern (last 30 days)
        now = datetime.now(timezone.utc)
        cutoff = now - timedelta(days=30)
        recent_bookings = [b for b in bookings if b.timestamp >= cutoff]
        
        recent_total = len(recent_bookings)
        recent_cancelled = len([b for b in recent_bookings if b.status == "cancelled"])
        recent_cancel_rate = (recent_cancelled / recent_total * 100) if recent_total > 0 else 0
        
        risk_score = 0.0
        details = []
        
        # High overall cancellation rate
        if cancellation_rate > 30:
            risk_score += 30
            details.append(f"High cancellation rate: {cancellation_rate:.1f}%")
        elif cancellation_rate > 15:
            risk_score += 15
            details.append(f"Elevated cancellation rate: {cancellation_rate:.1f}%")
        
        # Recent spike in cancellations
        if recent_cancel_rate > cancellation_rate * 1.5 and recent_cancel_rate > 20:
            risk_score += 15
            details.append(f"Recent cancellation spike: {recent_cancel_rate:.1f}%")
        
        # Disputes are critical
        if dispute_rate > 5:
            risk_score += 25
            details.append(f"High dispute rate: {dispute_rate:.1f}%")
        elif dispute_rate > 2:
            risk_score += 10
            details.append(f"Elevated disputes: {dispute_rate:.1f}%")
        
        if not details:
            details.append(f"Normal pattern: {cancellation_rate:.1f}% cancellations")
        
        return {
            "risk_score": min(risk_score, 50),
            "contribution": min(risk_score, 50) / 100,
            "details": ", ".join(details),
            "cancellation_rate": cancellation_rate,
            "dispute_rate": dispute_rate
        }

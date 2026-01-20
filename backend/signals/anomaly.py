from typing import List, Dict, Any
from collections import Counter
from models.booking import Booking

class AnomalySignal:
    """Detects device and geo anomalies (mocked for demonstration)"""
    
    @staticmethod
    def calculate(bookings: List[Booking]) -> Dict[str, Any]:
        """Calculate anomaly risk signal based on device and geo patterns"""
        if not bookings:
            return {"risk_score": 0.0, "contribution": 0.0, "details": "No bookings"}
        
        # Analyze device patterns
        devices = [b.device_id for b in bookings if b.device_id]
        locations = [b.geo_location for b in bookings if b.geo_location]
        
        risk_score = 0.0
        details = []
        
        # Multiple devices (could indicate account sharing or fraud)
        if len(devices) > 0:
            unique_devices = len(set(devices))
            device_ratio = unique_devices / len(bookings)
            
            if device_ratio > 0.7 and len(bookings) > 10:
                risk_score += 20
                details.append(f"High device variability: {unique_devices} devices")
            elif device_ratio > 0.5 and len(bookings) > 10:
                risk_score += 10
                details.append(f"Multiple devices: {unique_devices}")
        
        # Geographic spread
        if len(locations) > 0:
            unique_locations = len(set(locations))
            location_ratio = unique_locations / len(bookings)
            
            if location_ratio > 0.6 and len(bookings) > 10:
                risk_score += 15
                details.append(f"Unusual geo spread: {unique_locations} locations")
        
        # Rapid location changes (same day bookings from different locations)
        if len(locations) > 1:
            location_counter = Counter(locations)
            if len(location_counter) > 3 and len(bookings) < 20:
                risk_score += 10
                details.append("Rapid geographic movement")
        
        if not details:
            details.append("Normal device and location patterns")
        
        return {
            "risk_score": min(risk_score, 30),
            "contribution": min(risk_score, 30) / 100,
            "details": ", ".join(details),
            "unique_devices": len(set(devices)) if devices else 0,
            "unique_locations": len(set(locations)) if locations else 0
        }

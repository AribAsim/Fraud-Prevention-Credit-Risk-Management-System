from typing import List, Dict, Any
from datetime import datetime, timedelta, timezone
from models.booking import Booking
from models.agency import Agency
from signals.velocity import VelocitySignal
from signals.credit_util import CreditUtilizationSignal
from signals.cancellation import CancellationSignal
from signals.anomaly import AnomalySignal
from signals.network import NetworkSignal
import math

class TrustEngine:
    """Manages trust score evolution with time-aware logic"""
    
    # Trust evolution parameters
    TRUST_DECAY_RATE = 0.02  # Trust decays slowly over time without activity
    POSITIVE_ADJUSTMENT_RATE = 0.5  # Trust increases slowly with good behavior
    NEGATIVE_ADJUSTMENT_RATE = 1.5  # Trust decreases faster with bad behavior
    VOLATILITY_PENALTY = 0.3  # Penalty for erratic behavior
    RECOVERY_RATE = 0.3  # Trust recovers gradually after correction
    
    @staticmethod
    def calculate_trust_score(
        agency: Agency,
        bookings: List[Booking],
        previous_trust: float = None
    ) -> Dict[str, Any]:
        """Calculate updated trust score based on behavior signals"""
        
        # Initialize with current or default trust
        base_trust = previous_trust if previous_trust is not None else agency.trust_score
        
        # Calculate all signals
        velocity_signal = VelocitySignal.calculate(bookings)
        credit_signal = CreditUtilizationSignal.calculate(
            agency.credit_limit, 
            agency.credit_used
        )
        cancellation_signal = CancellationSignal.calculate(bookings)
        anomaly_signal = AnomalySignal.calculate(bookings)
        
        # 5. Network/Graph Analysis
        # Identify the latest booking to check its specific network connections
        latest_booking = bookings[-1] if bookings else None
        
        if latest_booking:
            # Update graph with latest knowledge (learning)
            NetworkSignal.update_graph(latest_booking, base_trust)
            # Check for contagion
            network_signal = NetworkSignal.calculate(latest_booking, agency.id)
        else:
            network_signal = {"risk_score": 0.0, "details": "No activity"}
        
        # Aggregate risk scores
        signals = {
            "velocity": velocity_signal,
            "credit_utilization": credit_signal,
            "cancellation": cancellation_signal,
            "anomaly": anomaly_signal,
            "network": network_signal
        }
        
        total_risk = (
            velocity_signal["risk_score"] +
            credit_signal["risk_score"] +
            cancellation_signal["risk_score"] +
            anomaly_signal["risk_score"] +
            network_signal["risk_score"]
        )
        
        # Calculate trust adjustment
        if total_risk > 60:
            # High risk - significant trust decrease
            trust_change = -total_risk * TrustEngine.NEGATIVE_ADJUSTMENT_RATE * 0.15
        elif total_risk > 30:
            # Moderate risk - moderate trust decrease
            trust_change = -total_risk * TrustEngine.NEGATIVE_ADJUSTMENT_RATE * 0.08
        elif total_risk < 10:
            # Low risk - gradual trust increase
            trust_change = (100 - base_trust) * TrustEngine.POSITIVE_ADJUSTMENT_RATE * 0.05
        else:
            # Neutral - minimal change
            trust_change = -total_risk * 0.05
        
        # Apply volatility penalty if behavior is erratic
        volatility_penalty = TrustEngine._calculate_volatility_penalty(bookings)
        trust_change -= volatility_penalty
        
        # Calculate new trust score
        new_trust = base_trust + trust_change
        new_trust = max(0.0, min(100.0, new_trust))  # Clamp between 0-100
        
        return {
            "trust_score": round(new_trust, 2),
            "change": round(trust_change, 2),
            "signals": signals,
            "total_risk": round(total_risk, 2),
            "volatility_penalty": round(volatility_penalty, 2),
            "reasoning": TrustEngine._generate_reasoning(
                trust_change, 
                signals, 
                total_risk
            )
        }
    
    @staticmethod
    def _calculate_volatility_penalty(bookings: List[Booking]) -> float:
        """Calculate penalty for erratic booking patterns"""
        if len(bookings) < 5:
            return 0.0
        
        # Analyze last 10 bookings for pattern volatility
        recent_bookings = sorted(bookings, key=lambda b: b.timestamp, reverse=True)[:10]
        amounts = [b.amount for b in recent_bookings]
        
        if not amounts:
            return 0.0
        
        # Calculate coefficient of variation
        mean_amount = sum(amounts) / len(amounts)
        if mean_amount == 0:
            return 0.0
        
        variance = sum((x - mean_amount) ** 2 for x in amounts) / len(amounts)
        std_dev = math.sqrt(variance)
        cv = std_dev / mean_amount
        
        # High coefficient of variation indicates erratic behavior
        if cv > 1.0:
            return min(cv * 5, 15)  # Cap penalty at 15 points
        
        return 0.0
    
    @staticmethod
    def _generate_reasoning(trust_change: float, signals: Dict, total_risk: float) -> str:
        """Generate human-readable reasoning for trust change"""
        if trust_change < -10:
            return f"Significant trust decrease due to high risk signals (total risk: {total_risk:.0f})"
        elif trust_change < -3:
            return f"Trust decreased due to moderate risk signals (total risk: {total_risk:.0f})"
        elif trust_change > 2:
            return "Trust increased due to consistent positive behavior"
        else:
            return "Trust stable with minor adjustments"

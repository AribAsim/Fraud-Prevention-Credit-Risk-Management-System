from typing import Dict, Any, List
from models.agency import Agency

class DecisionEngine:
    """Makes credit decisions based on trust and exposure"""
    
    # Decision thresholds
    TRUST_FREEZE_THRESHOLD = 30
    TRUST_REVIEW_THRESHOLD = 50
    TRUST_EXPAND_THRESHOLD = 80
    
    UTILIZATION_HIGH = 85
    UTILIZATION_MODERATE = 60
    
    @staticmethod
    def make_decision(
        trust_score: float,
        credit_limit: float,
        credit_used: float,
        signals: Dict[str, Any],
        booking_amount: float = None
    ) -> Dict[str, Any]:
        """Make a credit decision based on trust and current exposure"""
        
        utilization = (credit_used / credit_limit * 100) if credit_limit > 0 else 100
        
        # Extract risk signals
        total_risk = sum(
            signal.get("risk_score", 0) 
            for signal in signals.values()
        )
        
        # Decision logic
        decision_type = ""
        confidence = 0.0
        reasoning = ""
        risk_drivers = []
        
        # Critical conditions - Freeze
        if trust_score < DecisionEngine.TRUST_FREEZE_THRESHOLD:
            decision_type = "freeze"
            confidence = 0.95
            reasoning = f"Trust score critically low ({trust_score:.1f}/100). Credit frozen until review."
            risk_drivers.append(f"Critical trust: {trust_score:.1f}/100")
        
        elif utilization > DecisionEngine.UTILIZATION_HIGH and trust_score < 60:
            decision_type = "freeze"
            confidence = 0.90
            reasoning = f"High utilization ({utilization:.1f}%) combined with moderate trust ({trust_score:.1f}/100). Freeze to prevent over-exposure."
            risk_drivers.append(f"High utilization: {utilization:.1f}%")
            risk_drivers.append(f"Moderate trust: {trust_score:.1f}/100")
        
        # Review conditions
        elif trust_score < DecisionEngine.TRUST_REVIEW_THRESHOLD:
            decision_type = "review"
            confidence = 0.85
            reasoning = f"Trust score below threshold ({trust_score:.1f}/100). Manual review required."
            risk_drivers.append(f"Low trust: {trust_score:.1f}/100")
        
        elif utilization > DecisionEngine.UTILIZATION_HIGH:
            decision_type = "review"
            confidence = 0.80
            reasoning = f"Credit utilization high ({utilization:.1f}%). Review before additional credit extension."
            risk_drivers.append(f"High utilization: {utilization:.1f}%")
        
        # Monitor conditions
        elif utilization > DecisionEngine.UTILIZATION_MODERATE or (trust_score < 70 and total_risk > 30):
            decision_type = "monitor"
            confidence = 0.75
            reasoning = f"Moderate utilization ({utilization:.1f}%) or elevated risk. Approve with enhanced monitoring."
            if utilization > DecisionEngine.UTILIZATION_MODERATE:
                risk_drivers.append(f"Moderate utilization: {utilization:.1f}%")
            if total_risk > 30:
                risk_drivers.append(f"Elevated risk signals: {total_risk:.0f}")
        
        # Expand conditions
        elif trust_score > DecisionEngine.TRUST_EXPAND_THRESHOLD and utilization < 40:
            decision_type = "expand"
            confidence = 0.90
            reasoning = f"Excellent trust ({trust_score:.1f}/100) and low utilization ({utilization:.1f}%). Eligible for credit expansion."
            risk_drivers.append(f"High trust: {trust_score:.1f}/100")
            risk_drivers.append(f"Low utilization: {utilization:.1f}%")
        
        # Approve conditions
        else:
            decision_type = "approve"
            confidence = 0.85
            reasoning = f"Trust score acceptable ({trust_score:.1f}/100) with manageable utilization ({utilization:.1f}%). Approve booking."
        
        # Add signal-specific risk drivers
        for signal_name, signal_data in signals.items():
            if signal_data.get("risk_score", 0) > 15:
                risk_drivers.append(
                    f"{signal_name.replace('_', ' ').title()}: {signal_data.get('details', 'N/A')}"
                )
        
        return {
            "decision_type": decision_type,
            "confidence": confidence,
            "reasoning": reasoning,
            "risk_drivers": risk_drivers[:5],  # Top 5 drivers
            "trust_score": trust_score,
            "credit_utilization": utilization,
            "total_risk_score": total_risk
        }

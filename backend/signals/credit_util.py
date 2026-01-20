from typing import Dict, Any

class CreditUtilizationSignal:
    """Monitors credit usage patterns"""
    
    @staticmethod
    def calculate(credit_limit: float, credit_used: float) -> Dict[str, Any]:
        """Calculate credit utilization risk signal"""
        if credit_limit == 0:
            return {"risk_score": 100.0, "contribution": 1.0, "details": "No credit limit set"}
        
        utilization = (credit_used / credit_limit) * 100
        risk_score = 0.0
        details = []
        
        if utilization > 90:
            risk_score = 40
            details.append(f"Critical utilization: {utilization:.1f}%")
        elif utilization > 75:
            risk_score = 25
            details.append(f"High utilization: {utilization:.1f}%")
        elif utilization > 50:
            risk_score = 10
            details.append(f"Moderate utilization: {utilization:.1f}%")
        else:
            details.append(f"Healthy utilization: {utilization:.1f}%")
        
        return {
            "risk_score": risk_score,
            "contribution": risk_score / 100,
            "details": ", ".join(details),
            "utilization_pct": utilization
        }

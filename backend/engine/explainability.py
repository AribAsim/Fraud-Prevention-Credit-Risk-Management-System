from typing import Dict, Any, List

class ExplainabilityEngine:
    """Provides clear explanations for all decisions"""
    
    @staticmethod
    def explain_decision(decision: Dict[str, Any], signals: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive explanation for a decision"""
        
        # Sort signals by risk contribution
        signal_contributions = []
        for signal_name, signal_data in signals.items():
            signal_contributions.append({
                "signal": signal_name.replace("_", " ").title(),
                "risk_score": signal_data.get("risk_score", 0),
                "contribution": signal_data.get("contribution", 0),
                "details": signal_data.get("details", "N/A")
            })
        
        signal_contributions.sort(key=lambda x: x["risk_score"], reverse=True)
        
        # Generate corrective actions based on decision type
        corrective_actions = ExplainabilityEngine._generate_corrective_actions(
            decision["decision_type"],
            decision["risk_drivers"],
            signal_contributions
        )
        
        # Determine confidence level description
        confidence_level = ExplainabilityEngine._confidence_level(decision["confidence"])
        
        return {
            "decision": decision["decision_type"],
            "confidence": decision["confidence"],
            "confidence_level": confidence_level,
            "reasoning": decision["reasoning"],
            "top_risk_drivers": decision["risk_drivers"],
            "signal_breakdown": signal_contributions,
            "corrective_actions": corrective_actions,
            "trust_score": decision["trust_score"],
            "credit_utilization": decision["credit_utilization"],
            "investigation_log": decision.get("investigation_log", [])
        }
    
    @staticmethod
    def _generate_corrective_actions(
        decision_type: str, 
        risk_drivers: List[str], 
        signals: List[Dict]
    ) -> List[str]:
        """Generate specific corrective actions based on decision and signals"""
        actions = []
        
        if decision_type == "freeze":
            actions.append("Immediate account review required")
            actions.append("Contact agency to discuss credit terms and recent activity")
            actions.append("Investigate recent bookings for fraud patterns")
        
        elif decision_type == "review":
            actions.append("Schedule manual review within 24 hours")
            actions.append("Request additional documentation if needed")
            actions.append("Monitor next 3-5 transactions closely")
        
        elif decision_type == "monitor":
            actions.append("Enable real-time monitoring for next 7 days")
            actions.append("Set up alerts for unusual booking patterns")
            actions.append("Review again after 10 transactions")
        
        elif decision_type == "expand":
            actions.append("Consider increasing credit limit by 20-30%")
            actions.append("Offer premium booking privileges")
            actions.append("Maintain quarterly performance reviews")
        
        # Add signal-specific actions
        for signal in signals[:2]:  # Top 2 signals
            if signal["risk_score"] > 20:
                if "velocity" in signal["signal"].lower():
                    actions.append("Implement rate limiting on booking frequency")
                elif "cancellation" in signal["signal"].lower():
                    actions.append("Review cancellation policy compliance")
                elif "credit" in signal["signal"].lower():
                    actions.append("Discuss credit utilization with agency")
                elif "anomaly" in signal["signal"].lower():
                    actions.append("Verify device and location consistency")
        
        return actions[:5]  # Return top 5 actions
    
    @staticmethod
    def _confidence_level(confidence: float) -> str:
        """Convert confidence score to human-readable level"""
        if confidence >= 0.9:
            return "Very High"
        elif confidence >= 0.8:
            return "High"
        elif confidence >= 0.7:
            return "Moderate"
        else:
            return "Low"

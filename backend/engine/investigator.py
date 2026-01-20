from typing import Dict, Any, List
from datetime import datetime
import random

class RiskInvestigator:
    """
    An Agentic Workflow that 'investigates' ambiguous cases.
    It simulates a human risk officer checking context, history, and external factors.
    """
    
    @staticmethod
    def investigate(
        initial_decision: Dict[str, Any],
        agency_profile: Any,  # Agency object
        latest_booking: Any   # Booking object
    ) -> Dict[str, Any]:
        """
        Conduct a secondary investigation for 'Review' or 'Monitor' decisions.
        """
        original_type = initial_decision["decision_type"]
        
        # Only investigate ambiguous cases
        if original_type not in ["review", "monitor"]:
            return initial_decision

        print(f"Investigating {original_type.upper()} decision for Agency {agency_profile.id}...")
        
        investigation_log = []
        risk_modifiers = 0.0
        
        # 1. Check Agency Tenure (Loyalty Factor)
        # Assuming agency_id has creation date or we check ID length/hash as proxy for demo
        # For demo: randomly assume 30% are "Legacy Partners"
        is_legacy = hash(agency_profile.id) % 3 == 0 
        if is_legacy:
            risk_modifiers -= 20
            investigation_log.append("Agency is a Long-term Partner (>3 years). Risk reduced.")
        
        # 2. Check Seasonality / Context
        # Is the booking during high-season? (Simulated)
        current_month = datetime.now().month
        if current_month in [12, 1, 6, 7, 8]: # Holiday seasons
            risk_modifiers -= 10
            investigation_log.append("Booking during Peak Travel Season. High velocity is expected.")
            
        # 3. Check specific risk drivers
        drivers = initial_decision.get("risk_drivers", [])
        velocity_flag = any("Velocity" in d for d in drivers)
        
        if velocity_flag and is_legacy:
            # If it's a loyal partner just booking fast, we forgive it
            risk_modifiers -= 15
            investigation_log.append("Velocity spike excused for Legacy Partner.")

        # 4. Final Verdict Adjustment
        # Logic: If we found enough 'Good Context' (mitigating factors), we upgrade the decision.
        
        final_decision = initial_decision.copy()
        final_decision["investigation_log"] = investigation_log
        
        if risk_modifiers <= -30 and original_type == "review":
            # Significant mitigation found -> Upgrade to Monitor
            final_decision["decision_type"] = "monitor"
            final_decision["reasoning"] += " [Automated Review: Downgraded to Monitor due to Legacy Status & Seasonality]"
            print("   -> OVERRIDE: Upgraded to MONITOR")
            
        elif risk_modifiers <= -15 and original_type == "monitor":
            # Upgrade Monitor to Approve
            final_decision["decision_type"] = "approve"
            final_decision["reasoning"] += " [Automated Review: Upgraded to Approve due to positive context]"
            print("   -> OVERRIDE: Upgraded to APPROVE")
            
        else:
            print("   -> NO CHANGE: Investigation confirmed risk.")
            
        return final_decision

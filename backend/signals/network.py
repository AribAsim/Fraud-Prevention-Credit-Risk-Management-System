from typing import List, Dict, Any, Set
from models.booking import Booking

class NetworkSignal:
    """
    Detects collusion and fraud rings by analyzing relationships between agencies.
    (Graph Analysis: Shared Devices, IPs, etc.)
    """
    
    # Simulating a Graph Database in memory
    # Maps device_id -> Set of known agency_ids using it
    _device_graph: Dict[str, Set[str]] = {}
    
    # Cache of known bad actors (agency_ids with low trust)
    # in a real system, this would come from the Agency Database
    _known_bad_actors: Set[str] = set()

    @staticmethod
    def update_graph(booking: Booking, trust_score: float = None):
        """Update the knowledge graph with new connection data"""
        if not booking.device_id or not booking.agency_id:
            return

        # 1. Update Device Graph
        if booking.device_id not in NetworkSignal._device_graph:
            NetworkSignal._device_graph[booking.device_id] = set()
        NetworkSignal._device_graph[booking.device_id].add(booking.agency_id)
        
        # 2. Update Bad Actor List (if trust is provided and low)
        if trust_score is not None:
            if trust_score < 40:
                NetworkSignal._known_bad_actors.add(booking.agency_id)
            elif booking.agency_id in NetworkSignal._known_bad_actors and trust_score > 60:
                NetworkSignal._known_bad_actors.remove(booking.agency_id)

    @staticmethod
    def calculate(booking: Booking, current_agency_id: str) -> Dict[str, Any]:
        """
        Analyze network risk for this specific booking event.
        Returns risk score based on 'Guilt by Association'.
        """
        if not booking.device_id:
            return {"risk_score": 0.0, "details": "No device fingerprint"}

        # Who else uses this device?
        associated_agencies = NetworkSignal._device_graph.get(booking.device_id, set())
        
        # Exclude self
        others = associated_agencies - {current_agency_id}
        
        if not others:
            return {"risk_score": 0.0, "details": "New or exclusive device"}

        # Analyze the associates
        risk = 0.0
        details = []
        
        # 1. Multi-Accounting Risk (Too many agencies on one device)
        if len(others) >= 2:
            risk += 20 * len(others)
            details.append(f"Device shared with {len(others)} other agencies")
        elif len(others) == 1:
            risk += 10
            details.append(f"Device shared with agency {list(others)[0]}")

        # 2. Contagion Risk (Association with a Bad Actor)
        bad_associates = others.intersection(NetworkSignal._known_bad_actors)
        if bad_associates:
            risk += 50  # Critical risk
            details.append(f"LINKED TO FRAUDULENT AGENCY ({', '.join(bad_associates)})")

        return {
            "risk_score": min(risk, 100.0),
            "contribution": min(risk, 100.0) / 100.0,
            "details": "; ".join(details) if details else "Network clean",
            "associated_agencies": list(others)
        }

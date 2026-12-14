import math
from dataclasses import dataclass
from typing import List, Dict


@dataclass
class ResourceBatch:
    batch_id: str
    category: str
    quantity_kg: float
    hours_to_expiry: float
    latitude: float
    longitude: float


@dataclass
class BeneficiaryNode:
    node_id: str
    name: str
    required_kg: float
    urgency_level: int  # 1 (Low) to 5 (Critical)
    latitude: float
    longitude: float


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance in kilometers between two coordinates."""
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def compute_match_score(batch: ResourceBatch, node: BeneficiaryNode) -> Dict:
    """Compute weighted priority and proximity score for optimal allocation."""
    distance_km = haversine_distance(batch.latitude, batch.longitude, node.latitude, node.longitude)

    # Higher score for items closer to expiration (spoilage prevention)
    expiry_urgency = max(0.0, min(100.0, (48.0 - batch.hours_to_expiry) / 48.0 * 100.0))

    # Proximity score decays with distance
    proximity_score = max(0.0, 100.0 - (distance_km * 4.5))

    # Demand fulfillment ratio
    fulfillment_ratio = min(batch.quantity_kg, node.required_kg) / max(node.required_kg, 1.0) * 100.0

    # Weighted composite score
    total_score = (
        0.40 * expiry_urgency +
        0.30 * proximity_score +
        0.20 * (node.urgency_level * 20.0) +
        0.10 * fulfillment_ratio
    )

    return {
        "batch_id": batch.batch_id,
        "beneficiary": node.name,
        "distance_km": round(distance_km, 2),
        "allocated_kg": round(min(batch.quantity_kg, node.required_kg), 2),
        "priority_score": round(total_score, 2)
    }


def rank_allocations(batches: List[ResourceBatch], nodes: List[BeneficiaryNode]) -> List[Dict]:
    """Generate ranked allocation recommendations sorted by priority score."""
    recommendations = []
    for batch in batches:
        for node in nodes:
            match = compute_match_score(batch, node)
            if match["distance_km"] <= 20.0:
                recommendations.append(match)
    return sorted(recommendations, key=lambda x: x["priority_score"], reverse=True)


if __name__ == "__main__":
    sample_batches = [
        ResourceBatch("B-101", "Fresh Produce", 45.0, 6.0, 13.9667, 44.1833),
        ResourceBatch("B-102", "Bakery Goods", 20.0, 14.0, 13.9710, 44.1790),
    ]
    sample_nodes = [
        BeneficiaryNode("N-01", "Central Community Kitchen", 50.0, 5, 13.9690, 44.1810),
        BeneficiaryNode("N-02", "District Support Hub", 30.0, 3, 13.9850, 44.1950),
    ]

    results = rank_allocations(sample_batches, sample_nodes)
    for rank, item in enumerate(results, start=1):
        print(f"#{rank} | {item['batch_id']} -> {item['beneficiary']} | Score: {item['priority_score']} | Dist: {item['distance_km']} km")

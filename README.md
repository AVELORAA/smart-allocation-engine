# Smart Resource Allocation & Matching Engine

AI-powered priority ranking and resource matching engine for smart logistics and surplus redistribution.

## Overview
This module evaluates incoming resource batches against beneficiary demand nodes using a weighted scoring model that balances:
- **Expiration Urgency (40%):** Prioritizes time-sensitive items to reduce waste.
- **Geographic Proximity (30%):** Uses the Haversine formula to calculate real distance in kilometers.
- **Beneficiary Urgency (20%):** Factors in node criticality level (1 to 5).
- **Demand Fulfillment (10%):** Measures how effectively a batch addresses required volume.

## Project Structure
- `matcher.py` — Core data models, Haversine distance calculation, weighted scoring, and allocation ranking logic.

## Running the Sample Simulation
```bash
python matcher.py

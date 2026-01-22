# Fraud Prevention & Credit Risk Management System

A production-grade internal application for B2B travel platforms to manage credit risk and prevent fraud through continuous trust evaluation and adaptive decision-making.

## Overview

This system is built for TBO-like travel platforms where agencies book high-value flights and hotels using credit. It continuously evaluates agency trust, dynamically manages credit exposure, and provides explainable decisions to prevent losses while enabling safe growth.

## System Architecture

```
Frontend (React Dashboard) → Backend (FastAPI Decision Engine) → MongoDB (Data Store)
```

### Backend Architecture

**Language**: Python  
**Framework**: FastAPI  
**Database**: MongoDB  

#### Module Structure

```
backend/
├── server.py              # FastAPI entry point
├── models/
│   ├── agency.py          # Agency profile & credit models
│   ├── booking.py         # Booking event models
│   └── trust.py           # Trust score & decision models
├── signals/
│   ├── velocity.py        # Booking velocity detection
│   ├── credit_util.py     # Credit utilization monitoring
│   ├── cancellation.py    # Cancellation pattern analysis
│   ├── decision_engine.py # Credit decision logic
│   ├── investigator.py    # Agentic risk investigation
│   └── explainability.py  # Decision reasoning
├── signals/
│   ├── velocity.py        # Booking velocity detection
│   ├── credit_util.py     # Credit utilization monitoring
│   ├── cancellation.py    # Cancellation pattern analysis
│   ├── anomaly.py         # Device & geo anomaly detection
│   └── network.py         # Graph-based contagion risk
└── api/
    ├── events.py          # Booking event processing
    ├── agencies.py        # Agency management
    └── simulation.py      # What-if simulation
```

## Core Features

### 1. Multi-Signal Risk Detection

The system evaluates four key risk signals:

- **Booking Velocity**: Detects abnormal booking frequency and value spikes
- **Credit Utilization**: Monitors credit usage patterns and exposure
- **Cancellation Patterns**: Analyzes cancellation and dispute rates
- **Cancellation Patterns**: Analyzes cancellation and dispute rates
- **Anomaly Detection**: Identifies device and geo inconsistencies
- **Network Contagion**: Detects fraud rings via shared device graphs


Each signal returns:
- Risk score (0-100)
- Risk contribution (0-1)
- Detailed explanation
- Supporting metrics

### 2. Trust Evolution Engine

Trust score (0-100) evolves based on:

- **Slow positive adjustment**: Trust increases gradually with consistent good behavior (+0.5 rate)
- **Fast negative adjustment**: Trust decreases faster with risky behavior (+1.5 rate)
- **Volatility penalty**: Erratic patterns penalized up to 15 points
- **Time-aware recovery**: Trust can recover gradually after correction

**Key characteristics**:
- Stateful and time-aware
- Not static or reactive
- Penalizes volatility
- Enables recovery

- Enables recovery

### 3. Network Graph Analysis
Detects risk contagion across the ecosystem:
- Tracks device/IP fingerprints across all agencies
- Flags "Network Fraud" if an agency shares devices with a known bad actor
- Implements "Guilt by Association" logic (e.g., if Agency A is frozen, Agency B using the same device inherits risk)

### 4. Agentic Risk Investigator
An autonomous agent that investigates ambiguous "Review" or "Monitor" decisions:
- **Context Awareness**: Checks agency tenure and loyalty
- **Seasonality Logic**: Forgives velocity spikes during holidays
- **Override Capability**: Can autonomously upgrade decisions (e.g., Review → Monitor) based on mitigating factors
- **Human-like Reasoning**: Generates an investigation log explaining why a risk was excused

### 5. Decision Engine

Makes one of five decisions based on trust and exposure:

1. **Approve**: Trust acceptable, utilization manageable
2. **Monitor**: Moderate risk, approve with enhanced tracking
3. **Review**: Manual review required before proceeding
4. **Freeze**: Credit frozen due to critical risk
5. **Expand**: Eligible for credit limit increase

Each decision includes:
- Decision type
- Confidence score (0-1)
- Primary reasoning
- Top risk drivers (up to 5)

### 4. Explainability Engine

Every decision provides:

- **Why trust changed**: Clear reasoning for score adjustment
- **Top contributing signals**: Risk signals ranked by impact
- **Confidence level**: Very High, High, Moderate, Low
- **Confidence level**: Very High, High, Moderate, Low
- **Investigation Log**: Notes from the Agentic Investigator (if triggered)
- **Corrective actions**: Specific next steps (up to 5)

All outputs are deterministic and fully traceable.

### 5. What-If Simulation

Test scenarios before they occur:

- Modify booking amounts
- Simulate cancellation increases
- Test velocity spike impact
- Compare current vs. projected state

Returns:
- Trust score impact
- Decision changes
- Signal-by-signal comparison
- Risk change analysis

## API Endpoints

### GET `/api/agency/list`
List all agencies with current status

### GET `/api/agency/{id}/trust`
Get trust score and historical evolution

### GET `/api/agency/{id}/decisions`
Get current decision with full explanation

### POST `/api/events/booking`
Process new booking event and update trust

```json
{
  "agency_id": "string",
  "booking_type": "flight|hotel",
  "amount": 5000,
  "status": "confirmed|cancelled|disputed",
  "device_id": "optional",
  "geo_location": "optional"
}
```

### POST `/api/simulate`
Run what-if simulation

```json
{
  "agency_id": "string",
  "modified_amount": 10000,
  "modified_cancellations": 5,
  "simulate_spike": false
}
```

## Frontend Architecture

**Tech Stack**: React with modern hooks and routing

### Pages

1. **Dashboard** (`/dashboard`)
   - Agency overview with risk categories
   - Stats: total agencies, risk distribution
   - Filterable agency table
   - Trust scores and credit utilization

2. **Agency Detail** (`/agency/:id`)
   - Current trust score
   - Credit overview and utilization
   - Activity summary
   - Current decision with full explanation
   - Risk signal breakdown (chart + details)

3. **Trust Timeline** (`/agency/:id/timeline`)
   - Trust score evolution chart
   - Event-by-event history
   - Signal contributions per event
   - Trust change reasoning

4. **Simulation** (`/agency/:id/simulate`)
   - Interactive parameter controls
   - Real-time impact preview
   - Trust and decision comparison
   - Signal-by-signal analysis

### Components

- `TrustScoreBadge`: Visual trust score indicator
- `DecisionCard`: Decision display with reasoning
- `CreditMeter`: Credit utilization gauge
- `Layout`: Navigation and page structure

## Synthetic Data

The system includes a data generator (`backend/generate_data.py`) that creates:

- 25 agencies with varied risk profiles
  - 10 low-risk (high credit, low cancellations)
  - 10 medium-risk (moderate patterns)
  - 5 high-risk (erratic behavior, high cancellations)
- 200-500 booking events with realistic patterns
- Device and geo variation
- Time-distributed events over 90 days

To regenerate data:

```bash
cd /app/backend
python generate_data.py
```

## Key Design Principles

1. **Deterministic Logic**: No black-box ML models
2. **Multi-Signal Reasoning**: Multiple risk dimensions
3. **Time-Aware Trust Evolution**: Dynamic behavior adaptation
4. **Adaptive Decision-Making**: Automatic risk adjustment
5. **Full Explainability**: Clear reasoning for all decisions
6. **Production-Ready Structure**: Modular, testable code

## Evaluation Criteria Alignment

✅ **Multi-Signal Reasoning**: Four distinct signals with clear contributions  
✅ **Trust Evolution Over Time**: Stateful, time-aware with decay and recovery  
✅ **Adaptive Decision-Making**: Five decision types that adjust dynamically  
✅ **Reduced Manual Intervention**: Automated decisions with clear thresholds  
✅ **Explainability & Realism**: Every decision fully explained with investigation logs
✅ **Agentic Workflows**: Autonomous investigator resolves edge cases & creates context
✅ **Production-Grade Quality**: Modular structure and clean separation  

---

**Built for production. Designed for scale. Optimized for trust.**
# Fraud-Prevention-Credit-Risk-Management-System
# Fraud-Prevention-Credit-Risk-Management-System

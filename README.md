# 🅿 Parking Lot Management System

A multi-level parking lot system built in Python following clean architecture principles — models, services, config, and utilities are all clearly separated.

---

## Project Structure

```
parking-lot-system/
├── main.py                    # Entry point (run this)
├── README.md
│
├── config/                    # Tunable constants
│   ├── lot_config.py          # Floor count, spots per size
│   └── pricing.py             # Hourly rates per vehicle type
│
├── src/
│   ├── cli.py                 # Interactive CLI
│   ├── models/
│   │   ├── vehicle.py         # Vehicle, VehicleType enum
│   │   ├── spot.py            # ParkingSpot, SpotSize enum
│   │   └── ticket.py          # ParkingTicket
│   ├── services/
│   │   ├── parking_lot.py     # Core business logic
│   │   └── fee_calculator.py  # Duration → fee
│   └── utils/
│       ├── display.py         # Formatted terminal output
│       └── exceptions.py      # Custom exception hierarchy
│
└── tests/
    └── test_parking_lot.py    # pytest test suite
```

---

## Setup

```bash
# No external dependencies required — pure stdlib + pytest for tests
pip install pytest

# Run the interactive CLI
python main.py

# Run tests
pytest tests/ -v
```

---

## Features

| Feature | Details |
|---|---|
| Multi-floor lot | Configurable via `config/lot_config.py` |
| Spot types | Small (motorcycle), Medium (car), Large (truck) |
| Auto-allocation | Nearest available spot from Floor 1 upward |
| Unique tickets | 8-char alphanumeric ticket IDs |
| Fee calculation | Ceil-rounded hourly billing, minimum 1 hour |
| Availability report | Per-floor and overall breakdown with progress bars |
| Duplicate guard | Same vehicle cannot park twice |

---

## Configuration

### `config/lot_config.py`
```python
NUM_FLOORS = 3
SPOTS_PER_FLOOR = {
    SpotSize.SMALL: 10,   # motorcycle
    SpotSize.MEDIUM: 20,  # car
    SpotSize.LARGE: 5,    # truck
}
```

### `config/pricing.py`
```python
HOURLY_RATES = {
    VehicleType.MOTORCYCLE: 20.0,  # ₹/hr
    VehicleType.CAR:        40.0,
    VehicleType.TRUCK:      80.0,
}
MINIMUM_HOURS = 1.0
```

---

## Design Decisions

- **Dataclasses** for models — clean, typed, no boilerplate.
- **Enums** for `VehicleType` and `SpotSize` — prevents string typos.
- **Custom exception hierarchy** — callers can catch broadly (`ParkingLotError`) or narrowly (`NoSpotAvailableError`).
- **Config separated from logic** — change pricing or lot layout without touching business logic.
- **CLI separated from service** — `ParkingLot` can be imported and used programmatically without any CLI involvement.

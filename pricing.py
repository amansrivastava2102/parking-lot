from src.models.vehicle import VehicleType

# Rates in INR per hour
HOURLY_RATES: dict[VehicleType, float] = {
    VehicleType.MOTORCYCLE: 20.0,
    VehicleType.CAR: 40.0,
    VehicleType.TRUCK: 80.0,
}

# Minimum billing duration in hours
MINIMUM_HOURS: float = 1.0

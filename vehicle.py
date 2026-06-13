from enum import Enum
from dataclasses import dataclass


class VehicleType(Enum):
    MOTORCYCLE = "motorcycle"
    CAR = "car"
    TRUCK = "truck"


VEHICLE_TYPE_ALIASES = {
    "bike": VehicleType.MOTORCYCLE,
    "motorbike": VehicleType.MOTORCYCLE,
    "motorcycle": VehicleType.MOTORCYCLE,
    "car": VehicleType.CAR,
    "sedan": VehicleType.CAR,
    "suv": VehicleType.CAR,
    "truck": VehicleType.TRUCK,
    "van": VehicleType.TRUCK,
}


@dataclass
class Vehicle:
    vehicle_number: str
    vehicle_type: VehicleType

    def __post_init__(self):
        self.vehicle_number = self.vehicle_number.upper().strip()

    @staticmethod
    def parse_type(raw: str) -> VehicleType:
        key = raw.lower().strip()
        if key in VEHICLE_TYPE_ALIASES:
            return VEHICLE_TYPE_ALIASES[key]
        raise ValueError(
            f"Unknown vehicle type '{raw}'. "
            f"Valid types: {', '.join(VEHICLE_TYPE_ALIASES.keys())}"
        )

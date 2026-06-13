from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from .vehicle import VehicleType


class SpotSize(Enum):
    SMALL = "small"      # motorcycles
    MEDIUM = "medium"    # cars
    LARGE = "large"      # trucks


VEHICLE_TO_SPOT: dict[VehicleType, SpotSize] = {
    VehicleType.MOTORCYCLE: SpotSize.SMALL,
    VehicleType.CAR: SpotSize.MEDIUM,
    VehicleType.TRUCK: SpotSize.LARGE,
}


@dataclass
class ParkingSpot:
    floor: int
    spot_number: int
    size: SpotSize
    is_occupied: bool = field(default=False)
    ticket_id: Optional[str] = field(default=None)

    @property
    def spot_id(self) -> str:
        return f"F{self.floor}-{self.spot_number:03d}"

    def occupy(self, ticket_id: str) -> None:
        self.is_occupied = True
        self.ticket_id = ticket_id

    def vacate(self) -> None:
        self.is_occupied = False
        self.ticket_id = None

    def can_fit(self, vehicle_type: VehicleType) -> bool:
        return self.size == VEHICLE_TO_SPOT[vehicle_type]

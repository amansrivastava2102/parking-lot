import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from .vehicle import Vehicle, VehicleType


@dataclass
class ParkingTicket:
    vehicle: Vehicle
    floor: int
    spot_number: int
    entry_time: datetime = field(default_factory=datetime.now)
    exit_time: Optional[datetime] = field(default=None)
    ticket_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8].upper())

    @property
    def is_active(self) -> bool:
        return self.exit_time is None

    def close(self) -> None:
        self.exit_time = datetime.now()

    def duration_hours(self) -> float:
        end = self.exit_time or datetime.now()
        delta = end - self.entry_time
        return max(delta.total_seconds() / 3600, 0)

    def __str__(self) -> str:
        return (
            f"Ticket [{self.ticket_id}] | "
            f"Vehicle: {self.vehicle.vehicle_number} ({self.vehicle.vehicle_type.value}) | "
            f"Spot: Floor {self.floor}, #{self.spot_number:03d} | "
            f"Entry: {self.entry_time.strftime('%Y-%m-%d %H:%M:%S')}"
        )

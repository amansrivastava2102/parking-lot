from typing import Optional

from ..models.spot import ParkingSpot, SpotSize, VEHICLE_TO_SPOT
from ..models.ticket import ParkingTicket
from ..models.vehicle import Vehicle, VehicleType
from ..utils.exceptions import (
    NoSpotAvailableError,
    TicketNotFoundError,
    VehicleAlreadyParkedError,
    InvalidTicketError,
)
from .fee_calculator import FeeCalculator
from config.lot_config import NUM_FLOORS, SPOTS_PER_FLOOR


class ParkingLot:
    """
    Multi-level parking lot manager.

    Floors and spot numbers are 1-indexed.
    Spots are numbered sequentially within each floor:
      1–SMALL_COUNT       → SMALL
      SMALL_COUNT+1–...   → MEDIUM
      ...                 → LARGE
    """

    def __init__(self):
        self._floors: dict[int, list[ParkingSpot]] = {}
        self._tickets: dict[str, ParkingTicket] = {}          # ticket_id → ticket
        self._active_vehicles: dict[str, str] = {}            # vehicle_number → ticket_id
        self._fee_calculator = FeeCalculator()
        self._build_lot()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _build_lot(self) -> None:
        for floor in range(1, NUM_FLOORS + 1):
            spots: list[ParkingSpot] = []
            spot_num = 1
            for size, count in SPOTS_PER_FLOOR.items():
                for _ in range(count):
                    spots.append(ParkingSpot(floor=floor, spot_number=spot_num, size=size))
                    spot_num += 1
            self._floors[floor] = spots

    def _find_spot(self, vehicle_type: VehicleType) -> Optional[ParkingSpot]:
        required_size = VEHICLE_TO_SPOT[vehicle_type]
        for floor_num in sorted(self._floors):
            for spot in self._floors[floor_num]:
                if not spot.is_occupied and spot.size == required_size:
                    return spot
        return None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def park_vehicle(self, vehicle_number: str, vehicle_type: VehicleType) -> ParkingTicket:
        """
        Allocates the nearest available spot for the vehicle.

        Raises:
            VehicleAlreadyParkedError: if the vehicle is already inside.
            NoSpotAvailableError: if no suitable spot exists.
        """
        vehicle_number = vehicle_number.upper().strip()

        if vehicle_number in self._active_vehicles:
            raise VehicleAlreadyParkedError(
                f"Vehicle {vehicle_number} is already parked "
                f"(ticket: {self._active_vehicles[vehicle_number]})."
            )

        spot = self._find_spot(vehicle_type)
        if spot is None:
            raise NoSpotAvailableError(
                f"No available {vehicle_type.value} spot at the moment."
            )

        vehicle = Vehicle(vehicle_number=vehicle_number, vehicle_type=vehicle_type)
        ticket = ParkingTicket(vehicle=vehicle, floor=spot.floor, spot_number=spot.spot_number)

        spot.occupy(ticket.ticket_id)
        self._tickets[ticket.ticket_id] = ticket
        self._active_vehicles[vehicle_number] = ticket.ticket_id

        return ticket

    def remove_vehicle(self, ticket_id: str) -> dict:
        """
        Releases the spot and returns fee details.

        Returns:
            {
                "ticket": ParkingTicket,
                "fee_details": { duration_hours, billable_hours, rate_per_hour, total_fee },
                "fee": float,
            }

        Raises:
            TicketNotFoundError: if ticket_id is unknown.
            InvalidTicketError: if the ticket is already closed.
        """
        ticket_id = ticket_id.upper().strip()

        if ticket_id not in self._tickets:
            raise TicketNotFoundError(f"Ticket '{ticket_id}' not found.")

        ticket = self._tickets[ticket_id]

        if not ticket.is_active:
            raise InvalidTicketError(f"Ticket '{ticket_id}' has already been processed.")

        fee_details = self._fee_calculator.preview(ticket)
        ticket.close()

        # Release spot
        floor_spots = self._floors[ticket.floor]
        for spot in floor_spots:
            if spot.ticket_id == ticket_id:
                spot.vacate()
                break

        del self._active_vehicles[ticket.vehicle.vehicle_number]

        return {
            "ticket": ticket,
            "fee_details": fee_details,
            "fee": fee_details["total_fee"],
        }

    def check_availability(self) -> dict:
        """
        Returns availability grouped by floor and spot size.

        Structure:
        {
            "floors": {
                1: { SpotSize.SMALL: {"total": 10, "available": 7}, ... },
                ...
            },
            "summary": { SpotSize.SMALL: {"total": 30, "available": 21}, ... }
        }
        """
        floors_data: dict[int, dict[SpotSize, dict]] = {}
        summary: dict[SpotSize, dict] = {s: {"total": 0, "available": 0} for s in SpotSize}

        for floor_num, spots in self._floors.items():
            floor_stats: dict[SpotSize, dict] = {s: {"total": 0, "available": 0} for s in SpotSize}
            for spot in spots:
                floor_stats[spot.size]["total"] += 1
                summary[spot.size]["total"] += 1
                if not spot.is_occupied:
                    floor_stats[spot.size]["available"] += 1
                    summary[spot.size]["available"] += 1
            floors_data[floor_num] = floor_stats

        return {"floors": floors_data, "summary": summary}

    def get_ticket(self, ticket_id: str) -> ParkingTicket:
        ticket_id = ticket_id.upper().strip()
        if ticket_id not in self._tickets:
            raise TicketNotFoundError(f"Ticket '{ticket_id}' not found.")
        return self._tickets[ticket_id]

import sys
import os
import time
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.services.parking_lot import ParkingLot
from src.models.vehicle import VehicleType
from src.utils.exceptions import (
    NoSpotAvailableError,
    TicketNotFoundError,
    VehicleAlreadyParkedError,
    InvalidTicketError,
)


@pytest.fixture
def lot():
    return ParkingLot()


# ── Park Vehicle ────────────────────────────────────────────────────────────

class TestParkVehicle:
    def test_park_car_returns_ticket(self, lot):
        ticket = lot.park_vehicle("MH12AB1234", VehicleType.CAR)
        assert ticket.ticket_id is not None
        assert ticket.vehicle.vehicle_number == "MH12AB1234"
        assert ticket.vehicle.vehicle_type == VehicleType.CAR
        assert ticket.floor >= 1
        assert ticket.spot_number >= 1

    def test_park_motorcycle(self, lot):
        ticket = lot.park_vehicle("MH12XY0001", VehicleType.MOTORCYCLE)
        assert ticket.vehicle.vehicle_type == VehicleType.MOTORCYCLE

    def test_park_truck(self, lot):
        ticket = lot.park_vehicle("MH12TK9999", VehicleType.TRUCK)
        assert ticket.vehicle.vehicle_type == VehicleType.TRUCK

    def test_duplicate_vehicle_raises(self, lot):
        lot.park_vehicle("MH12AB1234", VehicleType.CAR)
        with pytest.raises(VehicleAlreadyParkedError):
            lot.park_vehicle("MH12AB1234", VehicleType.CAR)

    def test_vehicle_number_normalised_to_uppercase(self, lot):
        ticket = lot.park_vehicle("mh12ab5678", VehicleType.CAR)
        assert ticket.vehicle.vehicle_number == "MH12AB5678"

    def test_spot_assigned_is_occupied_after_parking(self, lot):
        ticket = lot.park_vehicle("MH12AB1234", VehicleType.CAR)
        floor_spots = lot._floors[ticket.floor]
        matching = [s for s in floor_spots if s.spot_number == ticket.spot_number]
        assert len(matching) == 1
        assert matching[0].is_occupied


# ── Remove Vehicle ──────────────────────────────────────────────────────────

class TestRemoveVehicle:
    def test_remove_returns_fee(self, lot):
        ticket = lot.park_vehicle("MH12AB1234", VehicleType.CAR)
        result = lot.remove_vehicle(ticket.ticket_id)
        assert result["fee"] > 0

    def test_remove_frees_spot(self, lot):
        ticket = lot.park_vehicle("MH12AB1234", VehicleType.CAR)
        lot.remove_vehicle(ticket.ticket_id)
        floor_spots = lot._floors[ticket.floor]
        matching = [s for s in floor_spots if s.spot_number == ticket.spot_number]
        assert not matching[0].is_occupied

    def test_remove_allows_same_vehicle_to_repark(self, lot):
        ticket = lot.park_vehicle("MH12AB1234", VehicleType.CAR)
        lot.remove_vehicle(ticket.ticket_id)
        new_ticket = lot.park_vehicle("MH12AB1234", VehicleType.CAR)
        assert new_ticket.ticket_id != ticket.ticket_id

    def test_invalid_ticket_id_raises(self, lot):
        with pytest.raises(TicketNotFoundError):
            lot.remove_vehicle("FAKE1234")

    def test_double_exit_raises(self, lot):
        ticket = lot.park_vehicle("MH12AB1234", VehicleType.CAR)
        lot.remove_vehicle(ticket.ticket_id)
        with pytest.raises(InvalidTicketError):
            lot.remove_vehicle(ticket.ticket_id)

    def test_minimum_1_hour_billed(self, lot):
        ticket = lot.park_vehicle("MH12AB1234", VehicleType.CAR)
        result = lot.remove_vehicle(ticket.ticket_id)
        assert result["fee_details"]["billable_hours"] >= 1


# ── Availability ────────────────────────────────────────────────────────────

class TestAvailability:
    def test_availability_has_all_floors(self, lot):
        avail = lot.check_availability()
        from config.lot_config import NUM_FLOORS
        assert len(avail["floors"]) == NUM_FLOORS

    def test_availability_decreases_after_parking(self, lot):
        avail_before = lot.check_availability()
        from src.models.spot import SpotSize
        before = avail_before["summary"][SpotSize.MEDIUM]["available"]

        lot.park_vehicle("MH12AB1234", VehicleType.CAR)
        avail_after = lot.check_availability()
        after = avail_after["summary"][SpotSize.MEDIUM]["available"]

        assert after == before - 1

    def test_availability_restores_after_exit(self, lot):
        from src.models.spot import SpotSize
        ticket = lot.park_vehicle("MH12AB1234", VehicleType.CAR)
        avail_mid = lot.check_availability()["summary"][SpotSize.MEDIUM]["available"]

        lot.remove_vehicle(ticket.ticket_id)
        avail_final = lot.check_availability()["summary"][SpotSize.MEDIUM]["available"]

        assert avail_final == avail_mid + 1

    def test_no_spots_raises_error(self):
        """Fill all car spots and verify error on overflow."""
        from config.lot_config import NUM_FLOORS, SPOTS_PER_FLOOR
        from src.models.spot import SpotSize
        total_car_spots = NUM_FLOORS * SPOTS_PER_FLOOR[SpotSize.MEDIUM]

        lot = ParkingLot()
        for i in range(total_car_spots):
            lot.park_vehicle(f"TESTCAR{i:04d}", VehicleType.CAR)

        with pytest.raises(NoSpotAvailableError):
            lot.park_vehicle("OVERFLOW01", VehicleType.CAR)


# ── Fee Calculator ──────────────────────────────────────────────────────────

class TestFeeCalculator:
    def test_motorcycle_rate_lower_than_car(self, lot):
        t1 = lot.park_vehicle("BIKE0001", VehicleType.MOTORCYCLE)
        t2 = lot.park_vehicle("CAR00001", VehicleType.CAR)
        r1 = lot.remove_vehicle(t1.ticket_id)
        r2 = lot.remove_vehicle(t2.ticket_id)
        assert r1["fee"] < r2["fee"]

    def test_car_rate_lower_than_truck(self, lot):
        t1 = lot.park_vehicle("CAR00002", VehicleType.CAR)
        t2 = lot.park_vehicle("TRUCK001", VehicleType.TRUCK)
        r1 = lot.remove_vehicle(t1.ticket_id)
        r2 = lot.remove_vehicle(t2.ticket_id)
        assert r1["fee"] < r2["fee"]

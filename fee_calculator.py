import math

from ..models.ticket import ParkingTicket
from config.pricing import HOURLY_RATES, MINIMUM_HOURS


class FeeCalculator:
    """Calculates parking fees based on vehicle type and duration."""

    @staticmethod
    def calculate(ticket: ParkingTicket) -> float:
        hours = ticket.duration_hours()
        billable_hours = max(math.ceil(hours), MINIMUM_HOURS)
        rate = HOURLY_RATES[ticket.vehicle.vehicle_type]
        return billable_hours * rate

    @staticmethod
    def preview(ticket: ParkingTicket) -> dict:
        hours = ticket.duration_hours()
        billable_hours = max(math.ceil(hours), MINIMUM_HOURS)
        rate = HOURLY_RATES[ticket.vehicle.vehicle_type]
        fee = billable_hours * rate
        return {
            "duration_hours": round(hours, 2),
            "billable_hours": billable_hours,
            "rate_per_hour": rate,
            "total_fee": fee,
        }

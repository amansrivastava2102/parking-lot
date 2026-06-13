class ParkingLotError(Exception):
    """Base exception for all parking lot errors."""


class NoSpotAvailableError(ParkingLotError):
    """Raised when no suitable parking spot is available."""


class TicketNotFoundError(ParkingLotError):
    """Raised when a ticket ID cannot be located."""


class VehicleAlreadyParkedError(ParkingLotError):
    """Raised when a vehicle is already inside the lot."""


class InvalidTicketError(ParkingLotError):
    """Raised when operating on an already-closed ticket."""

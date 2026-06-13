"""
Interactive CLI for the Parking Lot Management System.
Run: python main.py
"""

from .services.parking_lot import ParkingLot
from .models.vehicle import Vehicle
from .utils.display import print_ticket, print_exit_summary, print_availability
from .utils.exceptions import ParkingLotError

MENU = """
╔══════════════════════════════════════╗
║    PARKING LOT MANAGEMENT SYSTEM     ║
╠══════════════════════════════════════╣
║  1. Park Vehicle                     ║
║  2. Remove Vehicle                   ║
║  3. Check Availability               ║
║  4. Exit                             ║
╚══════════════════════════════════════╝
"""


def run():
    lot = ParkingLot()
    print("\n✅  Parking Lot initialized successfully.")

    while True:
        print(MENU)
        choice = input("Enter choice (1-4): ").strip()

        if choice == "1":
            _park(lot)
        elif choice == "2":
            _remove(lot)
        elif choice == "3":
            _availability(lot)
        elif choice == "4":
            print("\n👋  Goodbye!\n")
            break
        else:
            print("❌  Invalid choice. Please enter 1–4.")


def _park(lot: ParkingLot):
    print("\n── Park Vehicle ──")
    vehicle_number = input("  Vehicle number : ").strip()
    vehicle_type_raw = input("  Vehicle type   : ").strip()

    try:
        vehicle_type = Vehicle.parse_type(vehicle_type_raw)
        ticket = lot.park_vehicle(vehicle_number, vehicle_type)
        print_ticket(ticket)
    except ParkingLotError as e:
        print(f"\n❌  {e}")


def _remove(lot: ParkingLot):
    print("\n── Remove Vehicle ──")
    ticket_id = input("  Ticket ID : ").strip()

    try:
        result = lot.remove_vehicle(ticket_id)
        print_exit_summary(result)
    except ParkingLotError as e:
        print(f"\n❌  {e}")


def _availability(lot: ParkingLot):
    availability = lot.check_availability()
    print_availability(availability)

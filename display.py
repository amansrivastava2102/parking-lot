from ..models.spot import SpotSize
from ..models.ticket import ParkingTicket

SEPARATOR = "=" * 55
THIN_SEP = "-" * 55

SIZE_LABEL = {
    SpotSize.SMALL: "Motorcycle (Small)",
    SpotSize.MEDIUM: "Car       (Medium)",
    SpotSize.LARGE: "Truck     (Large) ",
}


def print_ticket(ticket: ParkingTicket) -> None:
    print(f"\n{SEPARATOR}")
    print("          🎫  PARKING TICKET ISSUED")
    print(SEPARATOR)
    print(f"  Ticket ID     : {ticket.ticket_id}")
    print(f"  Vehicle No.   : {ticket.vehicle.vehicle_number}")
    print(f"  Vehicle Type  : {ticket.vehicle.vehicle_type.value.capitalize()}")
    print(f"  Floor         : {ticket.floor}")
    print(f"  Spot No.      : {ticket.spot_number:03d}")
    print(f"  Entry Time    : {ticket.entry_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(SEPARATOR)


def print_exit_summary(result: dict) -> None:
    ticket = result["ticket"]
    fd = result["fee_details"]
    print(f"\n{SEPARATOR}")
    print("          🚗  EXIT SUMMARY")
    print(SEPARATOR)
    print(f"  Ticket ID     : {ticket.ticket_id}")
    print(f"  Vehicle No.   : {ticket.vehicle.vehicle_number}")
    print(f"  Floor / Spot  : {ticket.floor} / #{ticket.spot_number:03d}")
    print(THIN_SEP)
    print(f"  Entry Time    : {ticket.entry_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Exit Time     : {ticket.exit_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Duration      : {fd['duration_hours']:.2f} hrs "
          f"→ billed {fd['billable_hours']} hr(s)")
    print(f"  Rate/hr       : ₹{fd['rate_per_hour']:.2f}")
    print(THIN_SEP)
    print(f"  TOTAL FEE     : ₹{fd['total_fee']:.2f}")
    print(SEPARATOR)


def print_availability(availability: dict) -> None:
    floors_data = availability["floors"]
    summary = availability["summary"]

    print(f"\n{SEPARATOR}")
    print("       🅿  PARKING LOT AVAILABILITY")
    print(SEPARATOR)

    for floor_num in sorted(floors_data):
        print(f"\n  Floor {floor_num}")
        print(f"  {THIN_SEP[2:]}")
        for size, stats in floors_data[floor_num].items():
            bar = _progress_bar(stats["available"], stats["total"])
            print(f"  {SIZE_LABEL[size]} : {bar}  "
                  f"{stats['available']:2d}/{stats['total']:2d}")

    print(f"\n  {THIN_SEP[2:]}")
    print("  OVERALL SUMMARY")
    print(f"  {THIN_SEP[2:]}")
    for size, stats in summary.items():
        bar = _progress_bar(stats["available"], stats["total"])
        print(f"  {SIZE_LABEL[size]} : {bar}  "
              f"{stats['available']:2d}/{stats['total']:2d}")
    print(SEPARATOR)


def _progress_bar(available: int, total: int, width: int = 10) -> str:
    if total == 0:
        return "[" + " " * width + "]"
    filled = round(available / total * width)
    return "[" + "█" * filled + "░" * (width - filled) + "]"

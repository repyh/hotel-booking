"""Command-line interface for the Hotel Booking application."""

from __future__ import annotations

from datetime import date, datetime
from typing import Callable, Dict

from src.bootstrap import create_sample_booking_service
from src.models.guest import Guest, LoyaltyTier
from src.services.booking_service import BookingService
from src.utils.exceptions import InvalidDateRangeError, RoomNotAvailableError, RoomNotFoundError
from src.utils.currency import format_rupiah

DATE_INPUT_FORMAT = "%Y-%m-%d"


def parse_date(value: str) -> date:
    """Convert string into date, raising ValueError on mismatch."""

    # Parser tunggal dipakai untuk menyamakan format input antar menu
    return datetime.strptime(value, DATE_INPUT_FORMAT).date()


def handle_show_rooms(service: BookingService) -> None:
    """Display full room inventory."""

    print("\nDaftar Kamar Tersedia:")
    for room in service.list_rooms():
        print("-", room.describe())


def handle_search_availability(service: BookingService) -> None:
    """Prompt user for search parameters and show availability."""

    try:
        capacity = int(input("Kapasitas minimal (jumlah tamu): "))
        check_in = parse_date(input(f"Tanggal check-in ({DATE_INPUT_FORMAT}): "))
        check_out = parse_date(input(f"Tanggal check-out ({DATE_INPUT_FORMAT}): "))
        available = service.search_available_rooms(capacity, check_in, check_out)
    except (ValueError, InvalidDateRangeError) as exc:
        print(f"Input tidak valid: {exc}")
        return

    if not available:
        print("Tidak ada kamar yang cocok untuk rentang tanggal tersebut.")
        return

    print("Kamar tersedia:")
    for room in available:
        print("-", room.describe())


def build_guest() -> Guest:
    """Collect guest data from stdin."""

    name = input("Nama lengkap tamu: ")
    email = input("Email tamu: ")
    phone = input("Nomor telepon: ")
    print("Pilih level loyalitas (basic/silver/gold/platinum):")
    tier_input = input("> ").strip().lower()
    tier_map = {
        "basic": LoyaltyTier.BASIC,
        "silver": LoyaltyTier.SILVER,
        "gold": LoyaltyTier.GOLD,
        "platinum": LoyaltyTier.PLATINUM,
    }
    tier = tier_map.get(tier_input, LoyaltyTier.BASIC)
    return Guest(full_name=name, email=email, phone=phone, loyalty_tier=tier)


def handle_create_booking(service: BookingService) -> None:
    """Guide user through booking creation."""

    guest = build_guest()
    room_id = input("Masukkan ID kamar yang ingin dipesan: ")
    try:
        check_in = parse_date(input(f"Tanggal check-in ({DATE_INPUT_FORMAT}): "))
        check_out = parse_date(input(f"Tanggal check-out ({DATE_INPUT_FORMAT}): "))
        include_breakfast = input("Termasuk sarapan? (y/n): ").strip().lower() == "y"
        booking = service.create_booking(
            guest=guest,
            room_id=room_id.strip(),
            check_in=check_in,
            check_out=check_out,
            include_breakfast=include_breakfast,
        )
    except (ValueError, InvalidDateRangeError) as exc:
        print(f"Terjadi kesalahan input: {exc}")
        return
    except RoomNotFoundError as exc:
        print(exc)
        return
    except RoomNotAvailableError as exc:
        print(exc)
        return

    print("\nBooking berhasil dibuat!")
    print(f"ID Booking : {booking.booking_id}")
    print(f"Nama Tamu   : {booking.guest.full_name}")
    print(f"Kamar       : {booking.room.describe()}")
    print(f"Total Biaya : {format_rupiah(booking.total_amount)}")


def handle_list_bookings(service: BookingService) -> None:
    """Print all bookings in the system."""

    bookings = list(service.list_bookings())
    if not bookings:
        print("Belum ada booking yang tercatat.")
        return

    print("\nDaftar Booking:")
    for booking in bookings:
        print(
            f"- {booking.booking_id} | {booking.guest.full_name} | {booking.room.room_id} | "
            f"{booking.check_in} -> {booking.check_out} | Status: {booking.status.value} | "
            f"Sisa tagihan: {format_rupiah(booking.outstanding_balance)}"
        )


def handle_record_payment(service: BookingService) -> None:
    """Record payment for a booking."""

    booking_id = input("Masukkan ID booking: ")
    try:
        amount = float(input("Nominal pembayaran: "))
        booking = service.record_payment(booking_id.strip(), amount)
    except (ValueError) as exc:
        print(f"Input tidak valid: {exc}")
        return
    except KeyError as exc:
        print(exc)
        return

    print(
        f"Pembayaran berhasil dicatat. Sisa tagihan: {format_rupiah(booking.outstanding_balance)}. "
        f"Status: {booking.status.value}"
    )


def main() -> None:
    """Entry point for interactive CLI."""

    service = create_sample_booking_service()
    handlers: Dict[str, Callable[[BookingService], None]] = {
        "1": handle_show_rooms,
        "2": handle_search_availability,
        "3": handle_create_booking,
        "4": handle_list_bookings,
        "5": handle_record_payment,
    }

    print("Selamat datang di Aplikasi Booking Hotel (berbasis OOP)")
    while True:
        print(
            "\nMenu:\n"
            "1. Lihat daftar kamar\n"
            "2. Cari ketersediaan kamar\n"
            "3. Buat booking baru\n"
            "4. Lihat daftar booking\n"
            "5. Catat pembayaran\n"
            "0. Keluar"
        )
        choice = input("Pilih menu: ").strip()
        if choice == "0":
            print("Terima kasih telah menggunakan aplikasi.")
            break
        handler = handlers.get(choice)
        if handler is None:
            print("Pilihan tidak dikenal. Silakan coba lagi.")
            continue
        handler(service)


if __name__ == "__main__":
    main()

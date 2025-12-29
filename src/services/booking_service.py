"""Application service coordinating hotel bookings."""

from __future__ import annotations

from datetime import date
import uuid
from typing import Iterable, List

from src.models.booking import Booking, BookingStatus
from src.models.guest import Guest
from src.models.hotel import Hotel
from src.models.room import Room
from src.services.pricing import PricingContext, PricingStrategy
from src.utils.exceptions import InvalidDateRangeError, RoomNotAvailableError, RoomNotFoundError


class BookingService:
    """Coordinate booking operations with proper validation and pricing."""

    def __init__(self, hotel: Hotel, pricing_strategy: PricingStrategy) -> None:
        self._hotel = hotel
        self._pricing_strategy = pricing_strategy

    def search_available_rooms(
        self, capacity: int, check_in: date, check_out: date
    ) -> List[Room]:
        """Return rooms that satisfy capacity and availability constraints."""

        if capacity <= 0:
            raise ValueError("Kapasitas minimal harus 1.")
        if check_in >= check_out:
            raise InvalidDateRangeError("Rentang tanggal tidak valid.")

        available: List[Room] = []
        for room in self._hotel.list_rooms():
            if room.capacity < capacity:
                continue
            if self._hotel.is_room_available(room.room_id, check_in, check_out):
                available.append(room)
        return available

    def create_booking(
        self,
        guest: Guest,
        room_id: str,
        check_in: date,
        check_out: date,
        include_breakfast: bool = False,
    ) -> Booking:
        """Create and confirm a booking, returning the persisted instance."""

        guest.validate()
        if check_in >= check_out:
            raise InvalidDateRangeError("Tanggal check-in harus sebelum check-out.")

        try:
            room = self._hotel.get_room(room_id)
        except RoomNotFoundError as exc:
            raise exc

        if not self._hotel.is_room_available(room_id, check_in, check_out):
            raise RoomNotAvailableError(
                f"Room {room_id} tidak tersedia pada rentang tanggal tersebut."
            )

        context = PricingContext(
            check_in=check_in,
            check_out=check_out,
            loyalty_discount=guest.loyalty_tier.discount_rate,
            include_breakfast=include_breakfast,
        )

        total_amount = self._pricing_strategy.calculate(room, context)
        booking_id = str(uuid.uuid4())
        booking = Booking(
            booking_id=booking_id,
            guest=guest,
            room=room,
            check_in=check_in,
            check_out=check_out,
            total_amount=total_amount,
        )
        booking.confirm()
        self._hotel.register_booking(booking)
        return booking

    def cancel_booking(self, booking_id: str, reason: str | None = None) -> None:
        """Cancel an existing booking."""

        self._hotel.cancel_booking(booking_id, reason)

    def record_payment(self, booking_id: str, amount: float) -> Booking:
        """Record payment and return updated booking."""

        booking = self._hotel.get_booking(booking_id)
        booking.record_payment(amount)
        if booking.outstanding_balance == 0 and booking.status == BookingStatus.CONFIRMED:
            booking.mark_completed()
        return booking

    def get_booking(self, booking_id: str) -> Booking:
        """Retrieve a booking by id."""

        return self._hotel.get_booking(booking_id)

    def list_rooms(self) -> Iterable[Room]:
        """Expose hotel rooms for read-only operations."""

        return self._hotel.list_rooms()

    def list_bookings(self) -> Iterable[Booking]:
        """List all bookings currently registered."""

        return self._hotel.list_bookings()

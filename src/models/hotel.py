"""Hotel aggregate managing rooms and bookings."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Dict, Iterable, List

from .booking import Booking, BookingStatus
from .room import Room
from ..utils.exceptions import RoomNotFoundError


@dataclass
class Hotel:
    """Represents a hotel with rooms and bookings."""

    name: str
    _rooms: Dict[str, Room] = field(default_factory=dict)
    _bookings: Dict[str, Booking] = field(default_factory=dict)

    def add_room(self, room: Room) -> None:
        """Register a new room to the hotel inventory."""

        self._rooms[room.room_id] = room

    def get_room(self, room_id: str) -> Room:
        """Retrieve a room, raising when it does not exist."""

        try:
            return self._rooms[room_id]
        except KeyError as exc:
            raise RoomNotFoundError(f"Room dengan id {room_id} tidak ditemukan.") from exc

    def list_rooms(self) -> Iterable[Room]:
        """Return all registered rooms."""

        return self._rooms.values()

    def register_booking(self, booking: Booking) -> None:
        """Store booking in the hotel registry."""

        self._bookings[booking.booking_id] = booking

    def get_booking(self, booking_id: str) -> Booking:
        """Retrieve booking by identifier."""

        try:
            return self._bookings[booking_id]
        except KeyError as exc:
            raise KeyError(f"Booking dengan id {booking_id} tidak ditemukan.") from exc

    def active_bookings_for_room(self, room_id: str) -> List[Booking]:
        """Return bookings for room that are not cancelled."""

        bookings = [b for b in self._bookings.values() if b.room.room_id == room_id]
        return [b for b in bookings if b.status in {BookingStatus.PENDING, BookingStatus.CONFIRMED}]

    def is_room_available(self, room_id: str, check_in: date, check_out: date) -> bool:
        """Determine if a room is free for the given date range."""

        for booking in self.active_bookings_for_room(room_id):
            if booking.overlaps(check_in, check_out):
                return False
        return True

    def cancel_booking(self, booking_id: str, reason: str | None = None) -> None:
        """Cancel booking and update registry."""

        booking = self.get_booking(booking_id)
        booking.cancel(reason)

    def list_bookings(self) -> Iterable[Booking]:
        """Return all bookings."""

        return self._bookings.values()

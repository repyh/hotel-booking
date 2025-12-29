"""Unit tests for BookingService and related domain objects."""

from __future__ import annotations

import unittest
from datetime import date, timedelta

from src.models.guest import Guest, LoyaltyTier
from src.models.hotel import Hotel
from src.models.room import DeluxeRoom, StandardRoom
from src.services.booking_service import BookingService
from src.services.pricing import build_default_pricing_strategy
from src.utils.exceptions import InvalidDateRangeError, RoomNotAvailableError


class BookingServiceTestCase(unittest.TestCase):
    """Validate key scenarios for the booking workflow."""

    def setUp(self) -> None:
        hotel = Hotel(name="Test Hotel")
        hotel.add_room(StandardRoom(room_id="STD-1", capacity=2, base_rate=500_000))
        hotel.add_room(DeluxeRoom(room_id="DLX-1", capacity=3, base_rate=900_000))
        strategy = build_default_pricing_strategy(breakfast_fee=85_000.0)
        self.service = BookingService(hotel, strategy)
        self.guest = Guest(
            full_name="John Doe",
            email="john@example.com",
            phone="08123456789",
            loyalty_tier=LoyaltyTier.SILVER,
        )
        self.today = date.today()
        self.tomorrow = self.today + timedelta(days=1)
        self.two_days = self.today + timedelta(days=2)

    def test_create_booking_success(self) -> None:
        booking = self.service.create_booking(
            guest=self.guest,
            room_id="STD-1",
            check_in=self.today,
            check_out=self.tomorrow,
            include_breakfast=True,
        )

        self.assertEqual(booking.room.room_id, "STD-1")
        self.assertEqual(booking.status.value, "confirmed")
        self.assertGreater(booking.total_amount, 0)
        self.assertEqual(len(list(self.service.list_bookings())), 1)

    def test_create_booking_room_not_available(self) -> None:
        self.service.create_booking(
            guest=self.guest,
            room_id="STD-1",
            check_in=self.today,
            check_out=self.two_days,
        )
        with self.assertRaises(RoomNotAvailableError):
            self.service.create_booking(
                guest=self.guest,
                room_id="STD-1",
                check_in=self.today,
                check_out=self.two_days,
            )

    def test_create_booking_invalid_dates(self) -> None:
        with self.assertRaises(InvalidDateRangeError):
            self.service.create_booking(
                guest=self.guest,
                room_id="DLX-1",
                check_in=self.tomorrow,
                check_out=self.today,
            )

    def test_record_payment_marks_completed(self) -> None:
        booking = self.service.create_booking(
            guest=self.guest,
            room_id="DLX-1",
            check_in=self.today,
            check_out=self.two_days,
        )
        updated = self.service.record_payment(booking.booking_id, booking.total_amount)
        self.assertEqual(updated.status.value, "completed")
        self.assertEqual(updated.outstanding_balance, 0.0)
if __name__ == "__main__":
    unittest.main()

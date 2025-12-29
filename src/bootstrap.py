"""Shared bootstrap helpers for wiring up the hotel booking application."""

from __future__ import annotations

from src.models.hotel import Hotel
from src.models.room import DeluxeRoom, PenthouseRoom, StandardRoom, SuiteRoom
from src.services.booking_service import BookingService
from src.services.pricing import build_default_pricing_strategy


def create_sample_booking_service() -> BookingService:
    """Create a booking service instance with sample data and pricing logic."""

    hotel = Hotel(name="OOP Paradise Hotel")
    hotel.add_room(StandardRoom(room_id="STD-101", capacity=2, base_rate=550_000))
    hotel.add_room(
        StandardRoom(
            room_id="STD-102",
            capacity=2,
            base_rate=580_000,
            amenities=["Wi-Fi", "TV", "City View"],
        )
    )
    hotel.add_room(StandardRoom(room_id="STD-103", capacity=3, base_rate=620_000, amenities=["Wi-Fi", "TV", "Balcony"]))
    hotel.add_room(StandardRoom(room_id="STD-104", capacity=1, base_rate=480_000, amenities=["Wi-Fi"]))

    hotel.add_room(DeluxeRoom(room_id="DLX-201", capacity=3, base_rate=850_000))
    hotel.add_room(
        DeluxeRoom(
            room_id="DLX-202",
            capacity=3,
            base_rate=920_000,
            amenities=["Wi-Fi", "TV", "Mini Bar", "Breakfast", "City View"],
        )
    )

    hotel.add_room(SuiteRoom(room_id="STE-301", capacity=4, base_rate=1_300_000))
    hotel.add_room(
        SuiteRoom(
            room_id="STE-302",
            capacity=5,
            base_rate=1_500_000,
            amenities=["Wi-Fi", "Smart TV", "Mini Bar", "Breakfast", "Workspace", "Living Room", "Jacuzzi"],
        )
    )

    hotel.add_room(PenthouseRoom(room_id="PTH-401", capacity=6, base_rate=3_200_000))
    hotel.add_room(
        PenthouseRoom(
            room_id="PTH-402",
            capacity=6,
            base_rate=3_600_000,
            amenities=[
                "Private Elevator",
                "Panoramic View",
                "Butler Service",
                "Private Pool",
                "Wi-Fi",
                "Gourmet Kitchen",
                "Private Cinema",
            ],
        )
    )

    pricing_strategy = build_default_pricing_strategy(breakfast_fee=85_000.0)
    return BookingService(hotel, pricing_strategy)

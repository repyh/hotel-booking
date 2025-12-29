"""Room domain models demonstrating inheritance and polymorphism."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from src.utils.currency import format_rupiah


@dataclass
class Room:
    """Base room model with shared attributes and behavior."""

    room_id: str
    capacity: int
    base_rate: float
    amenities: List[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.capacity <= 0:
            raise ValueError("Kapasitas kamar harus lebih dari 0.")
        if self.base_rate <= 0:
            raise ValueError("Harga dasar kamar harus lebih dari 0.")

    @property
    def category(self) -> str:
        """Default category name for display."""

        return self.__class__.__name__.replace("Room", "").upper()

    @property
    def rate_multiplier(self) -> float:
        """Polymorphic multiplier, overridden by subclasses."""

        return 1.0

    def nightly_rate(self) -> int:
        """Calculate nightly rate after multiplier."""

        return int(round(self.base_rate * self.rate_multiplier))

    def describe(self) -> str:
        """Return human friendly summary of the room."""

        amenities = ", ".join(self.amenities) if self.amenities else "-"
        return (
            f"Room {self.room_id} | {self.category} | Kapasitas {self.capacity} orang | "
            f"Tarif: {format_rupiah(self.nightly_rate())} | Fasilitas: {amenities}"
        )


@dataclass
class StandardRoom(Room):
    """Standard room with baseline pricing."""

    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.amenities:
            self.amenities.extend(["Wi-Fi", "TV"])


@dataclass
class DeluxeRoom(Room):
    """Deluxe room with slight rate multiplier."""

    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.amenities:
            self.amenities.extend(["Wi-Fi", "TV", "Mini Bar", "Breakfast"])

    @property
    def rate_multiplier(self) -> float:
        return 1.3


@dataclass
class SuiteRoom(Room):
    """Suite room as premium option."""

    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.amenities:
            self.amenities.extend(
                ["Wi-Fi", "Smart TV", "Mini Bar", "Breakfast", "Workspace", "Living Room"]
            )

    @property
    def rate_multiplier(self) -> float:
        return 1.6


@dataclass
class PenthouseRoom(Room):
    """Penthouse room representing the top-tier luxury category."""

    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.amenities:
            self.amenities.extend(
                [
                    "Private Elevator",
                    "Panoramic View",
                    "Butler Service",
                    "Private Pool",
                    "Wi-Fi",
                    "Gourmet Kitchen",
                ]
            )

    @property
    def rate_multiplier(self) -> float:
        return 2.4

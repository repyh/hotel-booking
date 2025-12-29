"""Booking aggregate encapsulating guest, room, and scheduling information."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from enum import Enum
from typing import Optional

from .guest import Guest
from .room import Room
from ..utils.exceptions import InvalidDateRangeError, PaymentError


class BookingStatus(Enum):
    """Enumeration of supported booking lifecycles."""

    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


@dataclass
class Booking:
    """Represents a reservation for a single room."""

    booking_id: str
    guest: Guest
    room: Room
    check_in: date
    check_out: date
    status: BookingStatus = BookingStatus.PENDING
    total_amount: float = 0.0
    paid_amount: float = 0.0
    notes: Optional[str] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        if self.check_in >= self.check_out:
            raise InvalidDateRangeError("Tanggal check-out harus setelah check-in.")

    @property
    def nights(self) -> int:
        """Total nights for the booking."""

        return (self.check_out - self.check_in).days

    def overlaps(self, other_check_in: date, other_check_out: date) -> bool:
        """Check if two date ranges overlap."""

        return not (self.check_out <= other_check_in or self.check_in >= other_check_out)

    def confirm(self) -> None:
        """Confirm booking when payment or guarantee is ready."""

        if self.status == BookingStatus.CANCELLED:
            raise ValueError("Tidak dapat mengkonfirmasi booking yang sudah dibatalkan.")
        self.status = BookingStatus.CONFIRMED

    def cancel(self, reason: Optional[str] = None) -> None:
        """Cancel booking and optionally store a reason."""

        if self.status == BookingStatus.CANCELLED:
            raise ValueError("Booking sudah dibatalkan.")
        self.notes = reason
        self.status = BookingStatus.CANCELLED

    def mark_completed(self) -> None:
        """Mark booking as completed when stay has finished."""

        self.status = BookingStatus.COMPLETED

    def record_payment(self, amount: float) -> None:
        """Record a payment towards the booking balance."""

        if amount <= 0:
            raise PaymentError("Jumlah pembayaran harus positif.")
        self.paid_amount = round(self.paid_amount + amount, 2)

    @property
    def outstanding_balance(self) -> float:
        """Compute outstanding balance after payments."""

        balance = self.total_amount - self.paid_amount
        return round(balance if balance > 0 else 0.0, 2)

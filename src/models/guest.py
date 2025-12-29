"""Guest domain model and loyalty tier definition."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import re


class LoyaltyTier(Enum):
    """Represents supported loyalty tiers and their discount rates."""

    BASIC = 0.0
    SILVER = 0.05
    GOLD = 0.1
    PLATINUM = 0.15

    @property
    def discount_rate(self) -> float:
        """Return the decimal discount rate for the tier."""

        return self.value


_EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
_PHONE_PATTERN = re.compile(r"^[0-9+\- ]{8,}$")


@dataclass(frozen=True)
class Guest:
    """Represents a guest participating in the booking."""

    full_name: str
    email: str
    phone: str
    loyalty_tier: LoyaltyTier = LoyaltyTier.BASIC

    def validate(self) -> None:
        """Validate formatted contact data, raising ValueError on issues."""

        if not self.full_name.strip():
            raise ValueError("Nama tamu tidak boleh kosong.")
        if not _EMAIL_PATTERN.match(self.email):
            raise ValueError("Format email tamu tidak valid.")
        if not _PHONE_PATTERN.match(self.phone):
            raise ValueError("Nomor telepon tamu tidak valid.")

    def discount_for(self, amount: float) -> float:
        """Compute discount amount based on loyalty tier."""

        if amount < 0:
            raise ValueError("Nilai diskon tidak boleh negatif.")
        return round(amount * self.loyalty_tier.discount_rate, 2)

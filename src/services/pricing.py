"""Pricing strategies encapsulating business rules."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date

from src.models.room import Room


@dataclass(frozen=True)
class PricingContext:
    """Input parameters that influence dynamic pricing."""

    check_in: date
    check_out: date
    loyalty_discount: float = 0.0
    include_breakfast: bool = False
    taxes_rate: float = 0.1

    @property
    def nights(self) -> int:
        return (self.check_out - self.check_in).days


class PricingStrategy(ABC):
    """Strategy base class for computing total cost."""

    @abstractmethod
    def calculate(self, room: Room, context: PricingContext) -> float:
        raise NotImplementedError


class BasePricingStrategy(PricingStrategy):
    """Baseline strategy returning nightly rate times nights."""

    def calculate(self, room: Room, context: PricingContext) -> float:
        return float(room.nightly_rate() * context.nights)


class BreakfastAddonStrategy(PricingStrategy):
    """Add flat per-night fee when breakfast is requested."""

    def __init__(self, wrapped: PricingStrategy, breakfast_fee: float = 75_000.0) -> None:
        self._wrapped = wrapped
        self._breakfast_fee = breakfast_fee

    def calculate(self, room: Room, context: PricingContext) -> float:
        total = self._wrapped.calculate(room, context)
        if context.include_breakfast:
            total += context.nights * self._breakfast_fee
        return float(round(total))


class TaxStrategy(PricingStrategy):
    """Apply taxes after other adjustments."""

    def __init__(self, wrapped: PricingStrategy) -> None:
        self._wrapped = wrapped

    def calculate(self, room: Room, context: PricingContext) -> float:
        subtotal = self._wrapped.calculate(room, context)
        return float(round(subtotal * (1 + context.taxes_rate)))


class LoyaltyDiscountStrategy(PricingStrategy):
    """Apply loyalty discount at the end of the pipeline."""

    def __init__(self, wrapped: PricingStrategy) -> None:
        self._wrapped = wrapped

    def calculate(self, room: Room, context: PricingContext) -> float:
        total = self._wrapped.calculate(room, context)
        discount = total * context.loyalty_discount
        return float(round(total - discount))


def build_default_pricing_strategy(breakfast_fee: float = 10.0) -> PricingStrategy:
    """Convenience factory composing a reasonable pricing pipeline."""

    base = BasePricingStrategy()
    with_breakfast = BreakfastAddonStrategy(base, breakfast_fee=breakfast_fee)
    with_tax = TaxStrategy(with_breakfast)
    return LoyaltyDiscountStrategy(with_tax)

"""Utility helpers for working with Indonesian Rupiah currency."""

from __future__ import annotations


def format_rupiah(amount: float | int) -> str:
    """Return amount formatted as Indonesian Rupiah with thousand separators."""

    # Nilai dibulatkan agar format mengikuti kebiasaan mata uang Rupiah tanpa pecahan
    rounded = round(amount)
    formatted = f"{rounded:,.0f}".replace(",", ".")
    return f"Rp {formatted}"

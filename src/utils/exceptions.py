"""Custom exception hierarchy for the hotel booking domain."""

class BookingError(Exception):
    """Base class for booking related errors."""

    # Menjadi dasar agar setiap error domain dapat ditangkap secara spesifik maupun generik


class RoomNotFoundError(BookingError):
    """Raised when a room with the requested identifier does not exist."""


class RoomNotAvailableError(BookingError):
    """Raised when a room is already booked for the requested timespan."""


class InvalidDateRangeError(BookingError):
    """Raised when check-in and check-out dates are invalid or inverted."""


class PaymentError(BookingError):
    """Raised when the payment details are inconsistent with the booking."""

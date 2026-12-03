class SumiranG0Error(Exception):  # [R8] Base custom exception (<ThemeWord>G<group no>Error)
    """Base exception for all Sumiran Eco Camp domain and input errors."""

class InvalidBookingInputError(SumiranG0Error):  # [R8] Child exception 1
    """Raised when booking dates, guest counts, or identifiers are invalid."""

class BookingConflictError(SumiranG5Error):  # [R8] Child exception 2
    """Raised when a booking cannot be completed due to availability or state."""

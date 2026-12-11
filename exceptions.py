class SumiranG06Error(Exception):
    """Base exception for Sumiran Eco Camp (Group G06-A3B3)."""


class InvalidBookingInputError(SumiranG06Error):
    """Raised when booking, accommodation, visitor, or payment inputs are invalid."""


class BookingConflictError(SumiranG06Error):
    """Raised when a booking state or availability conflict occurs."""

    

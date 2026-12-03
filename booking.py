"""Booking management for Sumiran Eco Camp."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from exceptions import BookingConflictError, InvalidBookingInputError


@dataclass
class Booking:  # [R1] Class & object representing a camp reservation
    """Represents a reservation made by a visitor for an accommodation or add-ons."""

    total_bookings: int = field(default=0, init=False, repr=False)  # [R2] Class attribute counter

    booking_id: str
    visitor: Any
    accommodation: Any
    nights: int
    guests: int
    services: list[Any] = field(default_factory=list)
    rating: int = 3
    status: str = "CONFIRMED"

    def __post_init__(self) -> None:  # [R2] Constructor / state initialisation
        self.booking_id = self.validate_booking_id(self.booking_id)
        self.nights = self._validate_positive_int(self.nights, "Nights")
        self.guests = self._validate_positive_int(self.guests, "Guests")
        if not (1 <= self.rating <= 5):
            raise InvalidBookingInputError("Rating must be between 1 and 5.")
        Booking.total_bookings += 1

    @staticmethod  # [R7] Static method validating/formatting booking IDs
    def validate_booking_id(booking_id: str) -> str:
        """Validate and normalize a booking reference ID."""
        cleaned = booking_id.strip().upper()
        if not cleaned or len(cleaned) < 3:
            raise InvalidBookingInputError("Booking ID must be at least 3 characters.")
        return cleaned

    @staticmethod
    def _validate_positive_int(value: int, field_name: str) -> int:
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise InvalidBookingInputError(f"{field_name} must be a positive whole number.")
        return value

    @classmethod  # [R7] Class method creating a booking from raw inputs
    def from_raw_input(
        cls,
        booking_id: str,
        visitor: Any,
        accommodation: Any,
        nights_raw: str,
        guests_raw: str,
        services: list[Any] | None = None,
    ) -> Booking:
        """Create a Booking safely from string/raw user inputs."""
        try:
            nights = int(nights_raw)
            guests = int(guests_raw)
        except (TypeError, ValueError) as exc:
            raise InvalidBookingInputError("Nights and guests must be valid numbers.") from exc

        return cls(
            booking_id=booking_id,
            visitor=visitor,
            accommodation=accommodation,
            nights=nights,
            guests=guests,
            services=list(services) if services else [],
        )

    def add_service(self, service: Any) -> None:
        """Attach an add-on activity or dining order to this booking."""
        if service is None:
            raise InvalidBookingInputError("Service cannot be empty.")
        self.services.append(service)

    def cancel(self) -> None:
        """Cancel an active booking cleanly."""
        if self.status == "CANCELLED":
            raise BookingConflictError(f"Booking {self.booking_id} is already cancelled.")
        self.status = "CANCELLED"

    def calculate_subtotal(self) -> float:
        """Calculate base cost across accommodation and attached services."""
        total = 0.0
        if hasattr(self.accommodation, "calculate_cost"):
            total += float(self.accommodation.calculate_cost(self.nights))
        for item in self.services:
            if hasattr(item, "calculate_cost"):
                total += float(item.calculate_cost())
        return round(total, 2)

from abc import ABC, abstractmethod

try:
    from exceptions import InvalidBookingInputError, SumiranG06Error
except ImportError:
    from catalog import BookingError as SumiranG06Error
    InvalidBookingInputError = SumiranG06Error


class Payment(ABC):  # [R1, R4] [DNA-A]
    """Base class for all payment methods."""

    total_payments = 0  # [R2]

    def __init__(self, reference, amount_sen, rating=3):
        """Initialize booking reference, amount in sen, and rating (1-5)."""
        if not reference or not str(reference).strip():
            raise InvalidBookingInputError("Reference cannot be empty.")  # [R8]
        if isinstance(rating, bool) or not isinstance(rating, int) or not (1 <= rating <= 5):
            raise InvalidBookingInputError("Rating must be an integer between 1 and 5.")  # [R8]

        self.reference = str(reference).strip()
        self.amount_sen = amount_sen  # @amount_sen.setter [R3]
        self.rating = rating
        Payment.total_payments += 1

    # [R3] Encapsulation: private (_) attribute with @property validation
    @property
    def amount_sen(self):
        return self._amount_sen

    @amount_sen.setter
    def amount_sen(self, value):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise InvalidBookingInputError("Amount must be a positive integer in sen.")  # [R8]
        self._amount_sen = value

    # [DNA-B] Rating-based discount
    def total_amount(self):
        """Apply discount for high ratings (1-5)."""
        if self.rating == 5:
            return int(self._amount_sen * 0.90)  # 10% off
        elif self.rating == 4:
            return int(self._amount_sen * 0.95)  # 5% off
        return self._amount_sen

    @abstractmethod  # [R4]
    def process_payment(self):
        """Process payment and return payment details/receipt."""
        pass


class BankTransfer(Payment):  # [R5]
    """Payment via online bank transfer."""

    def __init__(self, reference, amount_sen, bank_ref, rating=3):
        """Initialize bank transfer with bank reference number."""
        super().__init__(reference, amount_sen, rating)
        if not bank_ref or not str(bank_ref).strip():
            raise InvalidBookingInputError("Bank reference is required.")  # [R8]
        self.bank_ref = str(bank_ref).strip()

    # [R6] Override process_payment() - Polymorphism
    def process_payment(self):
        total = self.total_amount()  # [DNA-B]
        return {
            "reference": self.reference,
            "method": "BankTransfer",
            "bank_ref": self.bank_ref,
            "total_amount": total,
            "status": "PAID_TRANSFER",
        }


class Cash(Payment):  # [R5]
    """Payment via cash at the counter."""

    def __init__(self, reference, amount_sen, cash_received, rating=3):
        """Initialize cash payment at counter."""
        super().__init__(reference, amount_sen, rating)
        if isinstance(cash_received, bool) or not isinstance(cash_received, int) or cash_received < 0:
            raise InvalidBookingInputError("Cash received must be a non-negative amount in sen.")  # [R8]
        self.cash_received = cash_received

    # [R6] Override process_payment() - Polymorphism
    def process_payment(self):
        total = self.total_amount()  # [DNA-B]
        if self.cash_received < total:
            raise SumiranG06Error("Insufficient cash received.")  # [R8]
        return {
            "reference": self.reference,
            "method": "Cash",
            "change_received": self.cash_received - total,
            "status": "PAID_CASH",
        }

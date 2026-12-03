from abc import ABC, abstractmethod
from catalog import BookingError

class Payment(ABC): #R10 [DNA-A]
    """ Base class for all payment methods"""
    
    total_payments = 0 #R2
    
    def __init__ (self, reference, amount_sen, rating = 3):
        """ Initialize booking reference, amount in sen, and ranting (1-5)."""
        if not reference:
            raise BookingError ("Reference cant be empty") #[R8]
        if rating < 1 or rating > 5 :
            raise BookingError (" Rating need to be between 1 and 5") #[R8]

        self.reference = reference
        self.amount_sen = amount_sen #@.setter [R3]
        self.rating = rating
        Payment.total_payments += 1

    #[R3] Encapsulation: private(-) attribute with @property validation
    @property
    def amount_sen(self):
        return self._amount_sen

    @amount_sen.setter
    def amount_sen(self, value):
        if value <= 0:
            raise BookingError ("Amount cannot be less than 0 / invalid payment amount") #[R8]
        self._amount_sen = value

    #DNA-B Rating
    def total_amount(self):
        """Apply discount for hight ratings"""
        if self.rating == 5:
            return int(self._amount_sen * 0.90) #10% off (can change how much % we want)
        elif self.rating == 4:
            return int(self._amount_sen * 0.95)
        return self._amount_sen

    @abstractmethod #[R4]
    def process_payment(self):
        """Process payment and return payment details/ receipt""" 
        pass

class BankTransfer(Payment):
    """Payment via online bank transfer"""

    def __init__(self, reference, amount_sen, bank_ref, rating=3): # rating=3 because its default between 1-5 (no discount)
        """Initialize bank transfer with bank reference number"""
        # [R5]Construct using super()
        super().__init__(reference, amount_sen, rating)
        if not bank_ref:
            raise BookingError ("Bank reference is requited") #[R8]
        self.bank_ref = bank_ref

    #[R6] Override process_payment() - Polymorphism
    def process_payment(self):
            total = self.total_amount() #[DNA-B]
            return {
                "reference": self.reference,
                "method": "BankTransfer",
                "total_amount": total,
                "status": "PAID_TRANSFER"
            }

class Cash(Payment):
    """Payment via cash at the counter"""
    def __init__(self, reference, amount_sen, cash_received, rating=3): #[R5]
        """Initislize cash payment at counter"""
        super().__init__(reference, amount_sen, rating)
        self.cash_received = cash_received

    #[R6]
    def process_payment(self):
            total = self.total_amount() #[DNA-B]
            if self.cash_received < total:
                raise BookingError("Insufficient cash received") #[R8]
            return {
                "reference": self.reference,
                "method": "Cash",
                "change_received": self.cash_received - total,
                "status": "PAID_CASH"
            }

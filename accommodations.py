from abc import ABC, abstractmethod
from catalog import STAYS

try:
    from exceptions import InvalidBookingInputError
except ImportError:
    InvalidBookingInputError = ValueError


class Accommodation(ABC):  # [R1, R4] Abstract base class for accommodations
    def __init__(self, unit_id, base_name, price, max_capacity):  # [R2]
        self.unit_id = unit_id
        self.base_name = base_name
        self.price = price
        self.max_capacity = max_capacity

    @property  # [R3] Encapsulation
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
            raise InvalidBookingInputError("Nightly rate must be greater than RM 0.")
        self._price = float(value)

    @property  # [R3] Encapsulation
    def max_capacity(self):
        return self._max_capacity

    @max_capacity.setter
    def max_capacity(self, value):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise InvalidBookingInputError("Capacity must be at least 1 guest.")
        self._max_capacity = value

    @abstractmethod  # [R4]
    def calculate_cost(self, nights):
        """Calculate total price for a given number of nights."""
        pass

    @abstractmethod  # [R4]
    def get_facilities(self):
        """Return a description of included facilities."""
        pass

    @abstractmethod  # [R4]
    def prepare_unit(self):
        """Return preparation steps."""
        pass


class Rooms(Accommodation):  # [R5] Inheritance
    def __init__(self, unit_id, base_name, price, max_capacity, room_available):
        super().__init__(unit_id, base_name, price, max_capacity)
        self.room_available = room_available

    def calculate_cost(self, nights):  # [R6] Polymorphism
        if isinstance(nights, bool) or not isinstance(nights, (int, float)) or nights <= 0:
            raise InvalidBookingInputError("Nights must be greater than 0.")
        return round(self.price * nights, 2)

    def get_facilities(self):
        return f"Indoor room (Max {self.max_capacity} guests)"

    def prepare_unit(self):
        return f"[{self.base_name}] Cleaning room and making beds."

    def display_room_types(self):
        room_keys = ("room", "hostel")
        for key in room_keys:
            stay = STAYS[key]
            print(f"{stay.name}: RM {stay.price_sen / 100:.2f}/night (Max {stay.capacity} guests)")


class Tents(Accommodation):  # [R5] Inheritance
    def __init__(self, unit_id, base_name, price, max_capacity, tent_type):
        super().__init__(unit_id, base_name, price, max_capacity)
        self.tent_type = tent_type

    def calculate_cost(self, nights):  # [R6] Polymorphism
        if isinstance(nights, bool) or not isinstance(nights, (int, float)) or nights <= 0:
            raise InvalidBookingInputError("Nights must be greater than 0.")
        return round(self.price * nights, 2)

    def get_facilities(self):
        return f"{self.tent_type} tent (Max {self.max_capacity} guests)"

    def prepare_unit(self):
        return f"[{self.base_name}] Checking tent pegs and placing sleeping mats."

    def display_tent_types(self):
        tent_keys = ("modern", "arabian", "small_site", "big_site")
        for key in tent_keys:
            stay = STAYS[key]
            print(f"- {stay.name}: RM {stay.price_sen / 100:.2f}/night (Max {stay.capacity} guests)")

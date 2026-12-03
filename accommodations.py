from abc import ABC, abstractmethod
from catalog import STAYS

try:
    from exceptions import InvalidBookingInputError
except ImportError:
    InvalidBookingInputError = ValueError

class Accommodation(ABC):
    def __init__(self, unit_id, base_name, price, max_capacity):
        self.unit_id = unit_id
        self.base_name = base_name
        self.price = price
        self.max_capacity = max_capacity

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        if value < 0:
            print("Nightly rate must be greater than RM 0.")
        self._price = value

    @property
    def max_capacity(self):
        return self._max_capacity

    @max_capacity.setter
    def max_capacity(self, value):
        if not isinstance(value, int) or value < 1:
            print("Capacity must be at least 1 guest.")
        self._max_capacity = value

    @abstractmethod
    def calculate_cost(self, nights):
        '''Calculate total price for a given number of nights.'''
        pass

    @abstractmethod
    def get_facilities(self):
        '''Return a description of included facilities.'''
        pass

    @abstractmethod
    def prepare_unit(self):
        '''Return preparation steps'''
        pass 


class Rooms(Accommodation):
    def __init__(self, unit_id, base_name, price, max_capacity, room_available):
        super().__init__(unit_id, base_name, price, max_capacity)
        self.room_available = room_available

    def calculate_cost(self, pernight):
        return self.price * pernight

    def get_facilities(self):
        return f"Indoor room (Max {self.max_capacity} guests)"

    def prepare_unit(self):
        return f"[{self.base_name}] Cleaning room and making beds."

    def display_room_types(self):
        room_keys = ("room", "hostel")
        for keys in room_keys:
            stay = STAYS[keys]
            print(f"{stay.name}: RM {stay.price_sen / 100:.2f}/night (Max {stay.capacity} guests)")

class Tents(Accommodation):
    def __init__(self, unit_id, base_name, price, max_capacity, tent_type):
        super().__init__(unit_id, base_name, price, max_capacity)
        self.tent_type = tent_type

    def calculate_cost(self, pernight):
        return self.price * pernight

    def get_facilities(self):
        return f"{self.tent_type} tent (Max {self.max_capacity} guests)"

    def prepare_unit(self):
        return f"[{self.base_name}] Checking tent pegs and placing sleeping mats."

    def display_tent_types(self):
        tent_keys = ("modern", "arabian", "small_site", "big_site")
        for keys in tent_keys:
            stay = STAYS[keys]
            print(f"- {stay.name}: RM {stay.price_sen / 100:.2f}/night (Max {stay.capacity} guests)")

if __name__ == "__main__":
    print("=== Testing My Accommodation Code ===")

    # 1. Create a Rooms object and a Tents object using your exact parameters
    room = Rooms("R01", "Air-Conditioned Room", 160.0, 2, 2)
    tent = Tents("T01", "Modern Tent", 60.0, 2, "Modern")

    print(" ")
    print("--- Room Types from Catalog ---")
    room.display_room_types()

    print("\n--- Tent Types from Catalog ---")
    tent.display_tent_types()

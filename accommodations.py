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

    @classmethod
    def from_catalog(cls, category):
        stay = STAYS[category]
        return cls(
            unit_id = stay.id,
            base_name = stay.name,
            price = stay.price_sen,
            max_capacity = stay.capacity
        )

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        if value > 0:
            self._price = float(value)
        else:
            return InvalidBookingInputError("The nightly rate must be greater than RM 0.")

    @property
    def max_capacity(self):
        return self._max_capacity

    @max_capacity.setter
    def max_capacity(self, value):
        if value > 0 and int(value):
            self._max_capacity = value
        else:
            return InvalidBookingInputError("Capaciy must be at least 1 guests and in a round number")

    @abstractmethod
    def room_detail(self):
        pass

    @abstractmethod
    def prepare_unit(self):
        pass

    @abstractmethod
    def calculate_cost(self):
        pass

class Rooms(Accommodation):
    def __init__(self, unit_id, base_name, price, max_capacity, room_available):
        super().__init__(unit_id, base_name, price, max_capacity)
        self.room_available = room_available

    def room_detail(self):
        detail = STAYS("hostel", "room")
        for detail in STAYS([6]):
            print(detail)

    def prepare_unit(self):
        return f"[{self.base_name}] Cleaning room and making beds."

    def calculate_cost(self):
        return 

class Tents(Accommodation):
    def __init__(self,unit_id, base_name, price, max_capacity, tent_types):
        super().__init__(unit_id, base_name, price, max_capacity)
        self.tent_types = tent_types

    def room_detail(self):
         detail = STAYS("hostel", "room")
         for detail in STAYS([6]):
            print(detail)
    
    def prepare_unit(self):
        return f"[{self.base_name}] Cleaning room and making beds."
    
    def calculate_cost(self):
        return 



c = Rooms("room", "Air-Conditioned Room", 160.0, 2, 2)
c.room_detail()

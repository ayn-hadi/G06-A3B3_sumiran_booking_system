try:
    from exceptions import InvalidBookingInputError
except ImportError:
    InvalidBookingInputError = ValueError


class CampActivities:  # [R1] Camp activity class
    """Represent an activity offered at Sumiran Eco Camp."""

    activity_count = 0  # [R2] Class attribute

    def __init__(self, activity_id, activity_name,
                 price_per_pax, pax_count=1):  # [R2]
        """Initialize activity information."""
        self.activity_id = activity_id
        self.activity_name = activity_name
        self.price_per_pax = price_per_pax
        self.pax_count = pax_count
        CampActivities.activity_count += 1

    @property  # [R3] Encapsulation
    def price_per_pax(self):
        return self._price_per_pax

    @price_per_pax.setter
    def price_per_pax(self, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            raise InvalidBookingInputError("Activity price must be a non-negative number.")
        self._price_per_pax = float(value)

    def display_activity(self):
        """Display activity details."""
        print("Activity ID:", self.activity_id)
        print("Activity Name:", self.activity_name)
        print("Price per Pax: RM", self.price_per_pax)
        print("Participants:", self.pax_count)

    def update_price(self, new_price):
        """Update the activity price."""
        self.price_per_pax = new_price

    def calculate_cost(self):
        """Calculate the total activity cost."""
        return round(self.price_per_pax * self.pax_count, 2)


class DiningOrder:  # [R1] Dining order class
    """Represent a dining order at Sumiran Eco Camp."""

    order_count = 0  # [R2] Class attribute

    def __init__(self, order_id, meal_category,
                 a_la_carte, price, available, pax_count=1):  # [R2]
        """Initialize dining order information."""
        self.order_id = order_id
        self.meal_category = meal_category
        self.a_la_carte = a_la_carte
        self.price = price
        self.available = available
        self.pax_count = pax_count
        DiningOrder.order_count += 1

    @property  # [R3] Encapsulation
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            raise InvalidBookingInputError("Dining price must be a non-negative number.")
        self._price = float(value)

    def display_menu(self):
        """Display dining order details."""
        print("Order ID:", self.order_id)
        print("Meal Category:", self.meal_category)
        print("A La Carte:", self.a_la_carte)
        print("Price: RM", self.price)
        print("Available:", self.available)
        print("Pax Count:", self.pax_count)

    def display_meal_category(self):
        """Display the meal category."""
        print("Meal Category:", self.meal_category)

    def check_availability(self):
        """Return the availability of the dining order."""
        return self.available

    def calculate_cost(self):
        """Calculate the total dining order cost."""
        return round(self.price * self.pax_count, 2)

try:
    from exceptions import InvalidBookingInputError
except ImportError:
    InvalidBookingInputError = ValueError


class Visitor:  # [R1] Visitor class
    """Represent a visitor at Sumiran Eco Camp."""

    visitor_count = 0  # [R2] Class attribute

    def __init__(self, visitor_id, full_name, email,
                 phone_number, group_size, notes):  # [R2]
        """Initialize visitor information."""
        self.visitor_id = visitor_id
        self.full_name = full_name
        self.email = email
        self.phone_number = phone_number
        self.group_size = group_size
        self.notes = notes
        Visitor.visitor_count += 1

    @property  # [R3] Encapsulation
    def group_size(self):
        return self._group_size

    @group_size.setter
    def group_size(self, value):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise InvalidBookingInputError("Group size must be a positive whole number.")
        self._group_size = value

    def display_info(self):
        """Display visitor information."""
        print("Visitor ID:", self.visitor_id)
        print("Name:", self.full_name)
        print("Email:", self.email)
        print("Phone:", self.phone_number)
        print("Group Size:", self.group_size)
        print("Notes:", self.notes)

    def place_booking(self, booking):
        """Link this visitor to a booking."""
        booking.visitor = self


class Staff:  # [R1] Staff class
    """Represent a staff member at Sumiran Eco Camp."""

    staff_count = 0  # [R2] Class attribute

    def __init__(self, staff_id, username, passcode):  # [R2]
        """Initialize staff information."""
        self.staff_id = staff_id
        self.username = username
        self.passcode = passcode
        Staff.staff_count += 1

    @property  # [R3] Encapsulation
    def passcode(self):
        return self._passcode

    @passcode.setter
    def passcode(self, value):
        if not (isinstance(value, str) and value.isdigit() and len(value) == 4):
            raise InvalidBookingInputError("Passcode must be a 4-digit number.")
        self._passcode = value

    def login(self):
        """Check the staff passcode."""
        entered_passcode = input("Enter passcode: ")

        if entered_passcode == self.passcode:
            print("Login successful.")
            return True

        print("Invalid passcode.")
        return False

    def view_booking(self):
        """Display booking information."""
        print("Viewing booking information.")

    def edit_booking(self):
        """Display booking editing information."""
        print("Editing booking information.")

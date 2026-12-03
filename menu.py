from app import main as launch_website
from catalog import STAYS, RENTALS, MEALS
from accommodations import Rooms, Tents
# [R9] Separate menu interface
def display_menu():
    print("\n=== SUMIRAN NATURESTAY ===")
    print("DNA: G__-A3B3-K67")
    print("1. Launch Booking Website")
    print("2. View Accommodation")
    print("3. View Equipment")
    print("4. View Meals")
    print("5. OOP Tour")
    print("0. Exit")

def get_choice():
    while True:
        choice = input("Enter your choice: ")

        if choice in ["0", "1", "2", "3", "4", "5"]:
            return choice

        print("Invalid choice. Please try again.")

def run_menu():
    while True:
        display_menu()
        choice = get_choice()

        if choice == "0":
            print("Thank you for visiting Sumiran NatureStay!")
            break
       elif choice == "1":
            import subprocess
            import sys
            subprocess.Popen([sys.executable, "app.py"])
        elif choice == "2":
            for stay in STAYS.values():
                print(stay.name, f"RM{stay.price_sen / 100:.2f}")
        elif choice == "3":
            for item in RENTALS.values():
                print(item.name, f"RM{item.price_sen / 100:.2f}")

        elif choice == "4":
            for meal in MEALS.values():
                print(meal.name, f"RM{meal.price_sen / 100:.2f}")
        elif choice == "5":
            oop_tour()

def oop_tour():
    print("\n=== OOP TOUR ===")
    print("Group DNA: G__-A3B3-K67")
     # [R6]
    print("\n[R6] Polymorphism")

    room = Rooms("R01", "Air-Conditioned Room", 160, 2, True)
    tent = Tents("T01", "Modern Tent", 60, 2, "Modern")

    units = [room, tent]

    for unit in units:
        print(unit.prepare_unit())
    print("\nEncapsulation")
    print("Original price:", room.price)
    room.price = 180
    print("Updated price:", room.price)
    print("\nInheritance")
    print(room.get_facilities())
    print(tent.get_facilities())
    print("Room ID:", room.unit_id)
    print("Tent ID:", tent.unit_id)
    print("\nAbstraction")
    print("Room cost:", room.calculate_cost(2))
    print("Tent cost:", tent.calculate_cost(2))

if __name__ == "__main__":
    run_menu()

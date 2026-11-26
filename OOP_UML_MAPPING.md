# OOP and UML planning reference

This is a teaching reference to help develop the future A1 UML and 40-slide workshop. It does not claim the app already has those artifacts.

## Actual Python classes

- `Stay` (`catalog.py`): immutable dataclass. Attributes `id`, `name`, `price_sen`, `capacity`, `inventory`, `tag`, `detail`, `image`, `published`.
- `Extra` (`catalog.py`): immutable dataclass for rentable accessories and sample food choices.
- `BookingError` (`catalog.py`): application-specific validation exception.
- `ClosingConnection` (`storage.py`): a `sqlite3.Connection` subclass that closes on context exit.
- `Repository` (`storage.py`): connection, inventory, quotes, reservation, payment status, guest ticket, login and audit persistence.
- `Handler` (`app.py`): `BaseHTTPRequestHandler` subclass for HTTP routes and static files.

## Genuine relations

- `Handler` depends on one configured `Repository` instance, one running service at a time (code-level dependency).
- `Repository` uses `STAYS`, `RENTALS` and `MEALS` catalogs; each contains `Stay` or `Extra` instances respectively.
- One `bookings` SQLite row has **one or more** `tickets` rows (1 → 1..*), determined by the number of guests.
- One ticket row has **zero or one** redemption (0..1 via nullable `used_at`).
- One booking has **zero or many** selected rental types and food types, stored as JSON dictionaries, not independent Python classes.
- A staff user may redeem many tickets; a redeemed ticket stores exactly one staff username.
- `Handler` inherits from `BaseHTTPRequestHandler` (hollow-triangle inheritance arrow points toward superclass).
- `ClosingConnection` inherits from `sqlite3.Connection`.
- `BookingError` inherits from `ValueError`.

## GUI flow

Visitor → choose stay & dates → quote → add extras → book → choose digital-demo confirmation / counter → confirmed ticket QR → mobile ticket details → staff validity check → one-time redemption.

## Multiplicity notes

Use multiplicities only on meaningful associations (bookings/tickets, user/tickets). Do not invent cardinalities on inheritance arrows or mere API method calls. Keep SQLite tables labelled `«SQLite»` to avoid presenting them as Python classes.

## Possible R1–R10 mapping

R1 classes/objects: `Stay`, `Extra`, `Repository`.
R2 constructors/state: dataclasses and Repository initialisation.
R3 encapsulation: `Repository` methods guard database writes; student property-validation extension can supplement it.
R4 abstraction: separation of HTTP, catalog and repository responsibilities.
R5 inheritance: `Handler(BaseHTTPRequestHandler)`, `ClosingConnection(sqlite3.Connection)`.
R6 polymorphism: HTTP `do_GET()` and `do_POST()` overriding base handler methods.
R7 class/static methods: `Repository._hash()` static method (and other reusable helpers).
R8 exceptions: `BookingError`, role checks and clear server errors.
R9 GUI mapping: `static/app.js` connects controls to Python API endpoints.
R10 code organisation: `main.py`, `app.py`, `storage.py`, `catalog.py`, tests and assets.

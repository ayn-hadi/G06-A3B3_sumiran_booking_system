# Sumiran NatureStay & Adventure Booking

**Independent educational prototype** based on public information about **Sumiran Eco Park & Resort**, Kuching, Sarawak. It is not its official website or booking/payment provider. **Digital payment and counter payment are simulations only**; no banking transaction takes place.

## Features

- **Authentic Sumiran resort media:** externally linked credited real camp photography and published source links. Some images show *camp context* rather than the specific room type; captions disclose this. Internet access is required for photos. Do not redistribute third-party media without permission.
- **Stays and sites:** A/C glamping, modern tents, Arabian tents, small and large camp pitches, hostel and sample A/C rooms.
- **Rental equipment:** LED lanterns, mats, chairs, picnic mats, weather shade (fictional example rental stock/prices).
- **Dining pre-orders:** Mi Jawa Sumiran, Nasi Ayam Penyet, RIMBA steamboat and a sample drink (fictional example food prices).
- **Combined quotes:** accommodation price × units × nights; equipment price × quantity × nights; meal cost × quantity, plus live availability checks.
- **Reservation concurrency:** SQLite write transaction and nightly capacity checks; cannot overbook the demo inventory.
- **Payment methods:** simulated digital approval OR pay-at-counter pending staff confirmation.
- **QR:** individual QR per guest, web URL opened by phone camera; status view, staff-only one-time redemption.
- **Guest wallet:** retrieve using reference and last four digits of phone, no compulsory email.
- **Staff/admin:** classroom accounts admin / 1234 and staff / 1234, counter confirmation, booking dashboard and one-time gate check; admins may cancel reservations.
- **Field guide:** six chapters, optional browser narration, official information links and map directions.
- **Main entry point** `main.py`, Windows launcher, Mac/Linux script and Jupyter Notebook launcher.

## Start directly from main.py

```bash
python -m pip install -r requirements.txt
python main.py
```

The `main.py` process starts the server and opens **Google Chrome automatically when installed** (otherwise your default browser). To let a phone reach the computer, use `python main.py --lan`. In Jupyter, the notebook launcher runs `python main.py --lan --no-browser` to avoid opening a second browser tab.

## Real campsite photographs

The site has a **Real Photos** gallery showing only genuine Sumiran photographs from the official site and venue-labelled listings. Images are externally linked and credited; some show resort context, not exact room category. Optional permission-cleared local files belong in `static/assets/pictures/`. If the source blocks external image loading, a source link is shown instead of a fake photo. See `docs/SOURCES_AND_MEDIA.md`.

## Start in Windows

Extract the entire folder. Follow `START_WINDOWS_CHROME.txt`, or use the Terminal:

```bash
python -m pip install -r requirements.txt
python main.py --lan
```

Chrome opens automatically; if needed, open `http://127.0.0.1:8732` manually. Use *My QR Pass → Show phone connection* on the same trusted Wi-Fi. A local QR is **not** available over the public internet; for that, deploy behind HTTPS using an appropriate production server and security controls.

### Private accounts

Run `python main.py --setup-staff` and `python main.py --setup-admin` to choose account names and passwords of at least 12 characters. The classroom server checks the reserved admin / 1234 and staff / 1234 accounts on every startup, correcting older passwords or roles. Use other usernames for custom credentials. Do not expose this demonstration to the public internet. Do not upload your local SQLite data file with real personal details.

### Jupyter launch

Open `Sumiran_Jupyter_Launcher.ipynb`, run the install cell and launch cell. Then visit the browser URL printed by the notebook.

## Test a booking

1. Choose an arrival date not on Tuesday, and a checkout date that does not include a Tuesday overnight stay.
2. Select one stay, units and number of guests; add optional equipment and meals.
3. Enter a **fictional test name and phone** for classroom demonstrations.
4. Select digital demo and confirm. In *My QR Pass*, choose **Complete demo digital payment**.
5. Each guest receives an individual QR image and webpage. Save it or scan with the phone's standard Camera app.
6. Staff sign in, open the scanned guest page and select **Staff: verify & record admission**, or paste the QR webpage URL in **Verify guest pass**, then confirm admission.
7. Second redemption is refused as `ALREADY_USED`. The pass is valid for check-in dates only.
8. Try **Pay at counter**: the pass remains pending until signed-in staff record the simulated counter payment.

**Important:** Staff redemption requires the current date to fall between the booked check-in and check-out dates. Testing a future booking should show `UPCOMING`, not admit early.

## Project file map

- `main.py`: Python entry point.
- `app.py`: HTTP API, QR image generation, browser and phone ticket pages, staff role protection.
- `catalog.py`: OOP dataclasses, reference prices, photo credits, quote calculations and date rules.
- `storage.py`: SQLite booking, demo payments, inventory, ticket verification and audit records.
- `static/index.html`: page shell and navigation.
- `static/style.css`: forest-resort theme, photography layouts, mobile responsive design.
- `static/app.js`: SPA navigation, reservation cart, handbook, wallet, staff and admin interfaces.
- `tests/`: 17 automated system checks.
- `docs/`: source/media and QR guides.

## Public-information accuracy

Public site pages list glamping (RM250/night), modern tents (RM60/night), Arabian tents (RM150/night), hostel (RM180/night), small campsite (RM30/spot), large campsite (RM50/spot) and some A/C rooms (from RM160/night). These are **published references**, not a live price list; hostel and room bookings can require separate quotation. **This project does not check real availability.** The physical camp lists Tuesday as its closure day. Equipment prices, rental quantities, café menu prices and some inventory counts are intentionally fictional examples. See `docs/SOURCES_AND_MEDIA.md` for links.

## Test suite

```bash
python -m unittest discover -s tests -v
```

This prototype is for teaching software development, not for collecting real bookings or money. A production version would require official consent, approved price/stock feeds, live payment integration, user privacy review, proper session management, HTTPS and real camera testing.

## V3 enhancements
Dedicated source-linked OOP Tour (20 class declarations, 13 domain/catalog, 4 exceptions, 3 infrastructure), staff scan preview and admission receipt history, PDF receipt with LAN QR, responsive header and mobile guest pass. See START_HERE.txt and docs/V3_QA.md.

V4: Both admin and staff can choose Staff desk > Download customer booking list (PDF). The export includes every booking, contact number, dates, accommodation, guest and admission counts, total and status. Keep the file private. An expired session returns to sign-in. The two demo accounts accept surrounding spaces and username case differences; incorrect passwords are rejected.

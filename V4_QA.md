# V4 reception login and booking report

- 27 automated Python tests passed, including the original 24 tests and three new V4 tests.
- Older admin/staff hashes and incorrect roles corrected at startup; custom username and existing booking preserved. 16 parallel/repeated HTTP logins with username case and whitespace variations produced unique valid session tokens. Incorrect passwords rejected.
- Both roles downloaded actual PDF bytes with an attachment filename. Unauthenticated and invalid sessions denied. Staff still cannot cancel reservations.
- All-record export tested on 161 bookings (dashboard still shows latest 150); empty report also generated. Sample PDF rendered and visually inspected with fictional customers.
- JavaScript syntax checked. Browser click/download and physical phone testing not performed in this turn. Existing QR/tour code retained.
- Demo accounts deliberately reset to 1234; never expose this server publicly. PDF contains customer contact information. Keep it internal and use fictional data for classroom demonstration.

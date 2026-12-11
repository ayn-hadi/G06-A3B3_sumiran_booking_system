# V3 verification

- All 24 Python tests pass: 21 original tests plus 3 enhancement tests.
- The enhanced tests cover both default logins, protected staff access, all ten source mappings, LAN QR decoding, individual ticket validity, counter payment, scan preview, one-time redemption, admission log, receipt PDF and staff/admin permission separation.
- Python compilation and JavaScript syntax passed.
- Offline Chromium rendering using the actual HTML/CSS/JS and generated API response fixtures: all ten lesson buttons and run-example buttons worked, no JS errors detected, tour fits at 1920/1366/1024/768/390/320 px and mobile guest pass fits at 390 px.
- Live local browser navigation was blocked by the environment. Full real browser navigation and physical phone connectivity are not verified.
- A one-page sample PDF was rendered and inspected. Its QR is illustrative and does not point to a persistent running server.
- Staff scan uses the phone native Camera then a staff verification link; no in-browser camera access is required. Admission is recorded only after explicit confirmation, only on valid stay dates.
- The source inventory counts declarations, not runtime object instances; some classes (e.g. CampActivities and Staff) remain teaching examples, and the actual authentication uses Repository. R9/R10 run buttons return explanatory system/module information rather than mutate the database.
- Original remote image sources retained; external availability not verified. No real payment or official booking. Default credentials for trusted classroom network only.

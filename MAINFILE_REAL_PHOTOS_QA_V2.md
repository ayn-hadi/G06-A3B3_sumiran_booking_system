# V2 validation

- Confirmed `python main.py --lan --no-browser --port 18732` launches a local HTTP server and serves `index.html`, `static/app.js` and `/api/catalog`.
- Confirmed `python main.py` includes automatic Chrome-first browser launching; this was checked in the source, but not verified on a user's desktop.
- Confirmed **21/21 automated tests passed** (4 new entry/photo tests and 17 existing booking/QR/backend tests).
- Confirmed 10 credited photo sources in the catalog; they are externally linked.
- Confirmed navigation includes the Real Photos page, image-source links and an appropriate non-photographic fallback if a photo cannot load.
- No photographs are included in the ZIP without redistribution permissions; the project does NOT create or substitute fake resort images.
- External image delivery and actual mobile-camera QR scanning must be checked on the user's devices and network.

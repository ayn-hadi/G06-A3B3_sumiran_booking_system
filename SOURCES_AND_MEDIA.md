# Source & Photo Attribution — Sumiran NatureStay

The media shown in the application are externally linked, not bundled as copyrighted image files. Some third-party images may be unavailable or blocked when hotlinked; an unavailable photo is not replaced with an unrelated photo. Verify reuse rights if this student project is published publicly.

## Public camp sources

- Official resort homepage: https://sumiranecocamp.biz.my/
- Official accommodation page: https://www.sumiranecocamp.biz.my/facilities-activities/accommodations1/
- Official camping rates and examples: https://sumiranecocamp.biz.my/tent/
- Official glamping information: https://sumiranecocamp.biz.my/glamping/
- Resort packages: https://sumiranecocamp.biz.my/facilities-activities/packages/
- Facilities, cafe and dining information: https://sumiranecocamp.biz.my/facilities-activities/facilities/
- Hours and contact information: https://www.sumiranecocamp.biz.my/contact/
- Additional genuine camp photographs: https://escabee.com/campsites/sumiran-eco-park-resort and https://www.booking.com/hotel/my/sumiran-eco-park-amp-resort.html

## Photo catalog

Image URLs, credits and source pages are stored in `catalog.py` as `MEDIA`. The **glamping** image is from the official Sumiran site and shows an A-frame unit. The **modern**, **arabian**, and **campsite** images are from identified third-party lodging/campsite listings. The **hostel** thumbnail is a real resort context photograph, not a verified hostel interior. The **room** thumbnail shows a genuine A-frame interior from a booking-platform listing and is not verified as the specific indoor room category. Labels and credits make these limitations clear.

## Project-specific assumptions and limitations

- Renting camping accessories online is an educational concept; the exact demo products, prices, quantity and stock are **not** claimed to be the resort's live rental catalogue.
- Café names are based on official descriptions; **all numeric meal prices shown are illustrative**.
- Accommodation rates are published reference values and can change.
- Direct bookings for some accommodation types require enquiry/quotation with the operator.
- Camp closed on Tuesdays (official visitor-facing pages).
- The application does not charge money, confirm a real reservation, or connect to resort management software.
- Use data from a real operator only with permission and safeguards.

## V2 media gallery and local photo overrides

The **Real Photos** page shows eight real Sumiran context and accommodation images, including two additional photos sourced from Sumiran-labelled Airpaz listings. These are link-based, not bundled. The `static/assets/pictures/README_FIRST.md` explains how to add permitted local copies by filename. `catalog.photo_catalog()` automatically selects a local image when present, without editing JavaScript. The images in the photo gallery must not be mistaken for confirmation of specific room allocations.

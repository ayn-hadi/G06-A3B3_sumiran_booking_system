# Mobile QR and Payment Demonstration

This document is for the independent classroom prototype.

1. Start the computer server with `python main.py --lan`.
2. Connect the phone and computer to the **same trusted Wi-Fi**; avoid guest/client isolation.
3. On the desktop site, select **My QR Pass → Show phone connection**. Scan the connection QR with the phone's normal camera. This opens the same Python server on the phone.
4. Make a guest booking and choose **Digital payment demo**. Complete the demo confirmation (no actual money moves) to reveal individual QR guest passes.
5. To test **Pay at counter**, log in using a staff account (created with `--setup-staff`) and confirm that booking's mock counter payment.
6. The QR link displays the guest reference, name, visit dates, stay and payment/validity status. Staff can redeem the ticket in the private staff desk with the URL/token.
7. A second redemption fails. A future-date booking cannot be redeemed before check-in.
8. If the phone says **Cannot reach this site**, check local IP, computer firewall, server status, Wi-Fi and whether a phone-hotspot isolates clients. A localhost (`127.0.0.1`) QR will not work from another device.
9. For outside-network scans, the operator must host the service with a public HTTPS domain and launch with `--public-url https://...`. This is not included as a production deployment.

For safety, use fake names and contacts when practising. Do not enter bank details. The digital payment button is explicitly a simulation.

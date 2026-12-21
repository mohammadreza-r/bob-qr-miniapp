# BOB QR Scanner — Phase 2 Prototype

## What this prototype tests
- A: Browser-side QR generation (no QR-generation API).
- B: Size, error correction, foreground/background colors, optional center logo.
- C: Camera scanning through the browser camera API.
- D: QR decoding from an image file inside the Mini App.
- E: Telegram Mini App `sendData()` communication.

## Dependencies
The HTML loads `qr-code-styling` and `html5-qrcode` from public CDNs. QR encoding/decoding happens in the browser after the scripts load; QR contents are not sent to a QR API. An internet connection is required to fetch the libraries. For a fully self-contained build, vendor the exact library files into the repository after reviewing their licenses.

## GitHub Pages deployment
1. Create a public GitHub repository, e.g. `bob-qr-miniapp`.
2. Upload `index.html` to the repository root.
3. In Settings -> Pages, select Deploy from a branch, `main`, and `/ (root)`.
4. Wait for the HTTPS URL to become available.
5. Configure the bot's reply-keyboard Web App button to use that URL.

GitHub Pages sites on GitHub Free must use a public repository. Do not put bot tokens, secrets, or private user data in this repository.

## Telegram communication
This prototype calls `Telegram.WebApp.sendData(JSON.stringify(payload))`.
Telegram documents this method as available only when the Mini App was opened from a `web_app` reply-keyboard button. It sends a `web_app_data` service message to the bot and closes the Mini App.

TBC should handle that update in its documented special-update handler for `message` data / `web_app_data`. Verify the exact TBC update object fields in your bot before relying on them.

The bot must use the actual Telegram message sender (`from_user.id`) for identity. Never trust a user ID included in the JSON payload.

## Known prototype limits
- No TBC bot handler is included yet; it must be tested in your TBC account.
- This is not a production security review.
- The prototype does not upload generated image bytes to Telegram; it sends the QR payload and settings. The bot-side PNG delivery path is a separate test.
- Camera permission and camera availability vary by Telegram client/platform.
- The CDN dependency means the application needs internet access to load its JS libraries.
- QR logo placement may reduce scan reliability. Test every logo/contrast combination.

## Test matrix
- [ ] Open the HTTPS page in a normal mobile browser.
- [ ] Generate a plain URL QR; scan it with a second device.
- [ ] Generate Persian Unicode text and scan it.
- [ ] Test L/M/Q/H correction.
- [ ] Test custom colors and ensure adequate contrast.
- [ ] Test logo with H correction and verify scan success.
- [ ] Test 256, 512, and 1024 exports.
- [ ] Scan a QR with the rear camera inside Telegram.
- [ ] Decode an uploaded PNG/JPEG.
- [ ] Open through a Telegram reply-keyboard Web App button.
- [ ] Press Send to bot and inspect the incoming TBC update.
- [ ] Confirm Telegram sender ID comes from the incoming message, not payload.

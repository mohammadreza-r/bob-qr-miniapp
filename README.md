# BOB QR Scanner

A Telegram bot and Mini App for making and reading QR codes.

## Features
- **Make:** text, link, file link, contact, Wi-Fi, email, SMS, phone, location and event codes.
- **Style:** patterns, corner shapes, gradient, colors, logo, image size and error correction.
- **Scan:** camera or picture; QR, Data Matrix, barcodes and other formats.
- **Send to bot:** delivers the exact PNG, or the scan result, to your chat.
- **Bot:** quick codes from text, help, admin panel, required channels, broadcast.

## Files
| File | Where it runs |
|---|---|
| `index.html` | GitHub Pages (the Mini App) |
| `worker.js` | Cloudflare Workers (relay to Telegram) |
| `tbc_any.py` | TBC, as the `*` command (the bot) |


## Screenshots
<p>
  <img src="screenshots/generate.png" width="220" alt="Generate tab">
  <img src="screenshots/styled-qr.png" width="220" alt="Styled QR code">
  <img src="screenshots/scan.png" width="220" alt="Scan result">
  <img src="screenshots/bot-chat.png" width="220" alt="Bot chat">
</p>

## Setup
1. **Worker:** in Cloudflare, create a Worker, paste `worker.js` and deploy. Under Settings → Variables and Secrets, add a **Secret** named `BOT_TOKEN`. Never commit the token.
2. **App:** put the Worker address in `API_URL` in `index.html`. In GitHub Settings → Pages, deploy from `main`, `/ (root)`.
3. **Bot:** paste `tbc_any.py` into the `*` command in TBC. Remove the `/start` and `/handler_web_app_data` commands. Set `ADMIN_IDS` in TBC only (send `/id` to get yours).
4. **Menu button:** in @BotFather, open your bot → Bot Settings → Menu Button, and enter the Pages URL.

If you fork this, change `ORIGIN` in `worker.js` and `APP_URL` in `tbc_any.py`.

## Using the app
Open it from the menu button or the **Open QR app** button under the welcome message. Apps opened from a reply-keyboard button cannot send, because Telegram gives them no signed user data.

## Privacy
- The app makes and reads codes on your device.
- **Send to bot** passes the picture or result through your Worker to Telegram. The Worker stores nothing.
- Codes made from chat messages use `api.qrserver.com`, so do not send passwords there.

## Limits
- QR codes hold at most about 3 KB; photos and documents are shared as links.
- Required channels apply to the bot, not to the Mini App itself.

## License
Free and open source under Apache 2.0. Created by Mamad_RC(mohammadreza-r). See LICENSE and NOTICE.

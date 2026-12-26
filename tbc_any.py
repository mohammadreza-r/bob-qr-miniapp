# TBC command name: *   (the only command you need; delete /start)
ADMIN_IDS = ["PUT_YOUR_ID_HERE"]   # send /id to the bot to see yours
APP_URL = "PUT_YOUR_GITHUB_OR_ELSE_PAGE_URL_HERE"
DEFAULT_WELCOME = "Send me any text or link and I will turn it into a QR code."
HELP = ("📖 <b>How to use me</b>\n\n"
        "✏️ <b>Quick code:</b> just send text or a link here.\n"
        "🎨 <b>Styled code:</b> open the app, choose a type, colors and a logo.\n"
        "📷 <b>Scan:</b> open the app and tap Scan.\n"
        "📤 <b>Send to bot:</b> sends your styled picture to this chat.\n\n"
        "🔒 Codes made in this chat use api.qrserver.com, so do not send passwords here.")

if message.chat.type == "private":
    text = message.text or ""
    is_admin = str(u) in ADMIN_IDS
    state = User.getData("state") if is_admin else None
    channels = (Bot.getData("channels") or "").split()
    welcome = Bot.getData("welcome") or DEFAULT_WELCOME

    if not User.getData("seen"):
        User.saveData("seen", "yes")
        Bot.saveData("users", int(Bot.getData("users") or 0) + 1)

    menu = [[{"text": "📖 Help"}]]
    if is_admin:
        menu[0].append({"text": "🛠 Admin"})
    main_kb = jsondumps({"keyboard": menu, "resize_keyboard": True})
    admin_kb = jsondumps({"keyboard": [
        [{"text": "📊 Stats"}, {"text": "📢 Broadcast"}],
        [{"text": "➕ Add channel"}, {"text": "➖ Remove channel"}],
        [{"text": "📝 Edit welcome"}, {"text": "⬅️ Back"}]], "resize_keyboard": True})
    cancel_kb = jsondumps({"keyboard": [[{"text": "✖️ Cancel"}]], "resize_keyboard": True})

    # Required channels (admins skip the check).
    missing = []
    if not is_admin:
        for ch in channels:
            try:
                status = bot.getChatMember(chat_id=ch, user_id=u).status
                if status in ["left", "kicked"]:
                    missing.append(ch)
            except:
                pass  # bot is no longer admin there: do not lock users out

    if text == "/id":
        bot.sendMessage("Your ID: " + str(u))

    elif missing:
        links = []
        for ch in missing:
            links.append([{"text": "📣 Join " + ch, "url": "https://t.me/" + ch[1:]}])
        bot.sendMessage("🔐 One step left. Please join to use this bot:",
                        reply_markup=jsondumps({"inline_keyboard": links}))
        bot.sendMessage("Then tap the button below.", reply_markup=jsondumps(
            {"keyboard": [[{"text": "✅ I've joined"}]], "resize_keyboard": True}))

    elif text.startswith("/start") or text in ["✅ I've joined", "⬅️ Back"]:
        User.saveData("state", "")
        bot.sendMessage("👋 Welcome!\n\n" + welcome, reply_markup=main_kb)
        bot.sendMessage("Styled codes, logos and scanning:", reply_markup=jsondumps(
            {"inline_keyboard": [[{"text": "✨ Open QR app", "web_app": {"url": APP_URL}}]]}))

    elif text in ["📖 Help", "/help"]:
        bot.sendMessage(HELP, parse_mode="HTML", reply_markup=main_kb)

    elif is_admin and text == "✖️ Cancel":
        User.saveData("state", "")
        bot.sendMessage("Cancelled.", reply_markup=admin_kb)

    elif is_admin and text in ["🛠 Admin", "/admin"]:
        User.saveData("state", "")
        bot.sendMessage("🛠 <b>Admin panel</b>", parse_mode="HTML", reply_markup=admin_kb)

    elif is_admin and text == "📊 Stats":
        bot.sendMessage("📊 Users: " + str(Bot.getData("users") or 0) +
                        "\n📣 Required channels: " + (", ".join(channels) or "none"))

    elif is_admin and text in ["➕ Add channel", "➖ Remove channel", "📝 Edit welcome", "📢 Broadcast"]:
        prompts = {"➕ Add channel": ["add", "Send the public channel as @name. First make me an admin in it."],
                   "➖ Remove channel": ["remove", "Send the @name to remove. Current: " + (", ".join(channels) or "none")],
                   "📝 Edit welcome": ["welcome", "Send the new welcome message."],
                   "📢 Broadcast": ["broadcast", "Send the message for all users."]}
        User.saveData("state", prompts[text][0])
        bot.sendMessage(prompts[text][1], reply_markup=cancel_kb)

    elif state and text:
        reply = "✅ Saved."
        keep = ""
        if state == "add":
            ch = text.strip().lower()
            if not re.match("^@[a-z0-9_]{4,32}$", ch):
                reply, keep = "That is not a channel name. Send it like @mychannel.", "add"
            else:
                try:
                    bot.getChatMember(chat_id=ch, user_id=u)
                    if ch not in channels:
                        channels.append(ch)
                    Bot.saveData("channels", " ".join(channels))
                except:
                    reply, keep = "I cannot check that channel. Make me an admin there, then send it again.", "add"
        elif state == "remove":
            ch = text.strip().lower()
            if ch in channels:
                channels.remove(ch)
                Bot.saveData("channels", " ".join(channels))
            else:
                reply = "That channel is not in the list."
        elif state == "welcome":
            Bot.saveData("welcome", text)
        elif state == "broadcast":
            User.saveData("draft", text)
            reply, keep = "Preview:\n\n" + text + "\n\nSend YES to deliver it to everyone.", "confirm"
        elif state == "confirm":
            if text == "YES":
                Bot.broadcast(function="send_message", text=User.getData("draft"))
                reply = "📢 Broadcast started."
            else:
                reply = "Broadcast cancelled."
        User.saveData("state", keep)
        bot.sendMessage(reply, reply_markup=cancel_kb if keep else admin_kb)

    elif message.photo:
        bot.sendMessage("To read a code from a picture, send /start, open the app and tap Scan.")
    elif not text:
        bot.sendMessage("Send me text or a link to make a QR code.")
    elif len(text) > 900:
        bot.sendMessage("That is too long for the chat. Please use the app.")
    else:
        bot.sendChatAction(chat_id=message.chat.id, action="upload_photo")
        bot.sendPhoto(photo="https://api.qrserver.com/v1/create-qr-code/?size=600x600&margin=20&data=" + rawurlencode(text),
                      caption="✅ Your QR code is ready")

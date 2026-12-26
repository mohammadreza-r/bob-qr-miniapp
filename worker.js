// Cloudflare Worker: receives a picture or scan result from the Mini App and
// sends it to that same Telegram user. Secret required: BOT_TOKEN.
const ORIGIN = "https://mohammadreza-r.github.io";
const enc = new TextEncoder();

async function hmac(key, text) {
  const k = await crypto.subtle.importKey("raw", key, { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return new Uint8Array(await crypto.subtle.sign("HMAC", k, enc.encode(text)));
}

// Telegram signs initData with the bot token, so the user ID cannot be faked.
async function verifiedUser(initData, token) {
  const p = new URLSearchParams(initData), hash = p.get("hash");
  p.delete("hash");
  const check = [...p].map(([k, v]) => `${k}=${v}`).sort().join("\n");
  const sig = await hmac(await hmac(enc.encode("WebAppData"), token), check);
  const hex = [...sig].map(b => b.toString(16).padStart(2, "0")).join("");
  if (hex !== hash) return { error: "BOT_TOKEN does not match the bot that opened the app" };
  if (Date.now() / 1000 - Number(p.get("auth_date")) > 86400) return { error: "Session expired. Close the app and open it again" };
  return { user: JSON.parse(p.get("user") || "null") };
}

export default {
  async fetch(request, env) {
    const reply = (text, status = 200) => new Response(text, { status, headers: { "Access-Control-Allow-Origin": ORIGIN } });
    if (request.method !== "POST") return reply("", request.method === "OPTIONS" ? 200 : 405);
    if (Number(request.headers.get("content-length")) > 6_000_000) return reply("Picture is too large", 413);
    const form = await request.formData();
    const token = (env.BOT_TOKEN || "").trim();
    if (!token) return reply("The Worker has no BOT_TOKEN secret", 500);
    const { user, error } = await verifiedUser(String(form.get("initData") || ""), token);
    if (!user) return reply(error || "No Telegram user in the sign-in data", 401);

    const out = new FormData(), photo = form.get("photo");
    out.append("chat_id", String(user.id));
    let method = "sendMessage";
    if (photo && typeof photo !== "string") {
      // sendDocument keeps the PNG exactly as designed, without recompression.
      method = "sendDocument";
      out.append("document", photo, "qr-code.png");
      out.append("caption", "✅ Your QR code");
    } else {
      out.append("text", ("Scanned result:\n" + (form.get("text") || "")).slice(0, 4096));
    }
    const res = await fetch(`https://api.telegram.org/bot${token}/${method}`, { method: "POST", body: out });
    return res.ok ? reply("ok") : reply("Telegram refused the message. Send /start to the bot first.", 502);
  }
};

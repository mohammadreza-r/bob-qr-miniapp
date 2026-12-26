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
  if (hex !== hash || Date.now() / 1000 - Number(p.get("auth_date")) > 86400) return null;
  return JSON.parse(p.get("user") || "null");
}

export default {
  async fetch(request, env) {
    const reply = (text, status = 200) => new Response(text, { status, headers: { "Access-Control-Allow-Origin": ORIGIN } });
    if (request.method !== "POST") return reply("", request.method === "OPTIONS" ? 200 : 405);
    if (Number(request.headers.get("content-length")) > 6_000_000) return reply("Picture is too large", 413);
    const form = await request.formData();
    const user = await verifiedUser(String(form.get("initData") || ""), env.BOT_TOKEN);
    if (!user) return reply("Please reopen the app from the bot", 401);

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
    const res = await fetch(`https://api.telegram.org/bot${env.BOT_TOKEN}/${method}`, { method: "POST", body: out });
    return res.ok ? reply("ok") : reply("Telegram refused the message. Send /start to the bot first.", 502);
  }
};

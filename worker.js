// quickadoo.com: Seite aus /public, dazu ein anonymer Tageszaehler. Gespeichert werden nur Summen (Raetselnummer, Ereignis, Anzahl).
// Es gibt absichtlich keine Adresse zum Auslesen: Die Zahlen sieht nur, wer Zugang zum Cloudflare-Konto hat.
const OK = new Set(["open", "start", "finish", "share", "practice", "back", "back1"]), DAY1 = Date.UTC(2026, 11, 24) / 864e5;
export default {
  async fetch(req, env) {
    if (new URL(req.url).pathname !== "/api/count") return env.ASSETS.fetch(req);
    const no = new Response(null, { status: 204, headers: { "cache-control": "no-store" } });
    if (req.method !== "POST" || req.headers.get("sec-fetch-site") !== "same-origin" || /bot|crawl|spider|headless/i.test(req.headers.get("user-agent") || "")) return no;
    const [e, n] = (await req.text()).slice(0, 40).split(":"), d = Math.floor(Date.now() / 864e5) - DAY1 + 1;
    if (!OK.has(e) || !/^\d{1,5}$/.test(n) || Math.abs(+n - d) > 1) return no;
    try { await env.DB.prepare("INSERT INTO zaehler (tag, was, anzahl) VALUES (?1, ?2, 1) ON CONFLICT (tag, was) DO UPDATE SET anzahl = anzahl + 1").bind(+n, e).run(); } catch (x) { console.log("zaehler", String(x)); }
    return no;
  },
};

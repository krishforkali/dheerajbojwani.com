// Shared review comments. Stored in Upstash Redis (added from the Vercel dashboard).
// No login: the Redis address and token are filled in by Vercel. Only this site may call it.

const URL_ = process.env.KV_REST_API_URL || process.env.UPSTASH_REDIS_REST_URL;
const TOKEN = process.env.KV_REST_API_TOKEN || process.env.UPSTASH_REDIS_REST_TOKEN;
const HASH = "review:comments";

async function redis(cmd) {
  const r = await fetch(URL_, { method: "POST", headers: { Authorization: "Bearer " + TOKEN }, body: JSON.stringify(cmd) });
  const j = await r.json();
  if (j.error) throw new Error(j.error);
  return j.result;
}
const str = (v, n) => String(v == null ? "" : v).slice(0, n);
const okId = (id) => /^c[a-z0-9]{6,30}$/.test(String(id));

module.exports = async (req, res) => {
  res.setHeader("Cache-Control", "no-store");
  if (req.method !== "POST") return res.status(405).json({ ok: false, error: "method" });
  if (!URL_ || !TOKEN) return res.status(500).json({ ok: false, error: "not set up" });
  let b = req.body;
  try { if (typeof b === "string") b = JSON.parse(b); } catch (e) { b = null; }
  if (!b || typeof b !== "object") return res.status(400).json({ ok: false, error: "bad request" });
  const origin = req.headers.origin;
  if (origin && origin.replace(/^https?:\/\//, "") !== req.headers.host) return res.status(403).json({ ok: false, error: "origin" });

  try {
    if (b.action === "list") {
      const flat = (await redis(["HGETALL", HASH])) || [];
      const items = [];
      for (let i = 1; i < flat.length; i += 2) { try { const c = JSON.parse(flat[i]); if (c && c.author === "Manager") c.author = "Furquan Sir"; items.push(c); } catch (e) {} }
      return res.status(200).json({ ok: true, items });
    }
    if (b.action === "add") {
      const it = b.item || {};
      if (!okId(it.id)) return res.status(400).json({ ok: false, error: "id" });
      const clean = { id: it.id, page: str(it.page, 200), key: str(it.key, 100), label: str(it.label, 120), idx: Number(it.idx) || 0, path: /^[0-9.]{0,300}$/.test(String(it.path || "")) ? String(it.path || "") : "", view: /^(desktop|phone:[a-z0-9]{1,10})$/.test(String(it.view || "")) ? String(it.view) : "",
        author: it.author === "Krish" ? "Krish" : "Furquan Sir", text: str(it.text, 4000), created: new Date().toISOString(), status: "open", fixedAt: "" };
      if (!clean.text.trim()) return res.status(400).json({ ok: false, error: "empty" });
      if ((await redis(["HLEN", HASH])) > 3000) return res.status(429).json({ ok: false, error: "full" });
      await redis(["HSET", HASH, clean.id, JSON.stringify(clean)]);
      return res.status(200).json({ ok: true, item: clean });
    }
    if (!okId(b.id)) return res.status(400).json({ ok: false, error: "id" });
    if (b.action === "del") { await redis(["HDEL", HASH, b.id]); return res.status(200).json({ ok: true }); }
    const raw = await redis(["HGET", HASH, b.id]);
    if (!raw) return res.status(404).json({ ok: false, error: "not found" });
    const it = JSON.parse(raw);
    if (b.action === "edit") it.text = str(b.text, 4000);
    else if (b.action === "status") { it.status = b.status === "fixed" ? "fixed" : "open"; it.fixedAt = it.status === "fixed" ? new Date().toISOString() : ""; }
    else return res.status(400).json({ ok: false, error: "action" });
    await redis(["HSET", HASH, b.id, JSON.stringify(it)]);
    return res.status(200).json({ ok: true });
  } catch (e) {
    return res.status(500).json({ ok: false, error: "server" });
  }
};

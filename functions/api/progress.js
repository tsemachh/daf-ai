// GET /api/progress → this user's saved progress + its version (updated_at).
// PUT /api/progress {data, base} → save. base = the version the client last saw: when another device saved in between,
// nothing is written and the reply is 409 {error:"conflict", data, updated_at}; the client merges and sends again.
// (Until 30.12.2026 a PUT overwrote blindly, so a tab left open on one device erased what another had saved.)
import { json } from "../_lib.js";
import { currentUser } from "./_auth.js";

const MAX = 300_000;

export async function onRequestGet({ request, env }) {
  const u = await currentUser(request, env);
  if (!u) return json({ ok: false, error: "signed_out" }, 401);
  const r = await env.DB.prepare("SELECT data, updated_at FROM progress WHERE user_id = ?").bind(u.id).first();
  return json({ ok: true, data: r ? JSON.parse(r.data) : null, updated_at: r ? r.updated_at : null });
}

const RANK = { opened: 1, learned: 2 };
/* a tab opened before versions existed sends no base: keep every mark the server has that this copy lacks */
function keepStored(old, data) {
  for (const [k, a] of Object.entries(old.pages || {})) {
    const b = data.pages[k]; if (!b) { data.pages[k] = a; continue; }
    b.s = b.s || {};
    for (const [id, v] of Object.entries(a.s || {})) if ((RANK[v] || 0) > (RANK[b.s[id]] || 0)) b.s[id] = v;
    for (const [id, v] of Object.entries(a.st || {})) if (b.s[id] !== "learned" && !(b.st && b.st[id])) (b.st = b.st || {})[id] = v;
    if (a.done && !b.done) b.done = a.done;
    if (a.quiz && (!b.quiz || a.quiz.best > b.quiz.best)) b.quiz = a.quiz;
  }
  data.days = [...new Set([...(data.days || []), ...(old.days || [])])].sort();
  if (old.last && (!data.last || old.last.ts > data.last.ts)) data.last = old.last;
  return data;
}

export async function onRequestPut({ request, env }) {
  if (!(request.headers.get("content-type") || "").includes("application/json")) return json({ ok: false, error: "bad_type" }, 415);
  const u = await currentUser(request, env);
  if (!u) return json({ ok: false, error: "signed_out" }, 401);
  const raw = await request.text();
  if (raw.length > MAX) return json({ ok: false, error: "too_big" }, 413);
  let b;
  try { b = JSON.parse(raw); } catch { return json({ ok: false, error: "bad_json" }, 400); }
  if (!b || !b.data || b.data.v !== 1 || !b.data.pages || typeof b.data.pages !== "object") return json({ ok: false, error: "bad_data" }, 400);
  const read = () => env.DB.prepare("SELECT data, updated_at FROM progress WHERE user_id = ?").bind(u.id).first();
  for (let i = 0; i < 4; i++) {
    const cur = await read(), now = new Date().toISOString();
    if (!cur) {
      const r = await env.DB.prepare("INSERT INTO progress (user_id, data, updated_at) VALUES (?,?,?) ON CONFLICT(user_id) DO NOTHING")
        .bind(u.id, JSON.stringify(b.data), now).run();
      if (r.meta.changes) return json({ ok: true, updated_at: now });
      continue;
    }
    if ("base" in b && b.base !== cur.updated_at) return json({ ok: false, error: "conflict", data: JSON.parse(cur.data), updated_at: cur.updated_at }, 409);
    const data = "base" in b ? b.data : keepStored(JSON.parse(cur.data), b.data);
    const r = await env.DB.prepare("UPDATE progress SET data = ?, updated_at = ? WHERE user_id = ? AND updated_at = ?")
      .bind(JSON.stringify(data), now, u.id, cur.updated_at).run();
    if (r.meta.changes) return json({ ok: true, updated_at: now });
  }
  return json({ ok: false, error: "busy" }, 503);
}

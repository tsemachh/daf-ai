// GET /api/stats/today → {users} for today only (home-page badge). Reads only today's rows, edge-cached 5 min.
import { json } from "../../_lib.js";
import { ensure, today } from "./_db.js";
import { cached } from "./_cache.js";

export async function onRequestGet(ctx) {
  const { env } = ctx;
  if (!env.DB) return json({ ok: false, error: "not_configured" }, 503);
  return cached(ctx, 300, async () => {
    await ensure(env.DB);
    const t = today();
    const r = await env.DB.prepare(`SELECT COUNT(*) AS users FROM visits WHERE day = ?`).bind(t).first();
    return json({ ok: true, today: t, users: r.users });
  });
}

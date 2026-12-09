// GET /api/stats/pages?days=N (1-30, default 14) → per-page daily counts (aggregates only).
import { json } from "../../_lib.js";
import { ensure, today } from "./_db.js";

export async function onRequestGet({ env, request }) {
  if (!env.DB) return json({ ok: false, error: "not_configured" }, 503);
  await ensure(env.DB);
  const n = Math.min(30, Math.max(1, parseInt(new URL(request.url).searchParams.get("days")) || 14));
  const { results } = await env.DB.prepare(
    `SELECT day, path, COUNT(*) AS users, SUM(views) AS views
     FROM page_hits WHERE day >= ? GROUP BY day, path ORDER BY day DESC, users DESC, views DESC`
  ).bind(today(n - 1)).all();
  const res = json({ ok: true, today: today(), rows: results });
  res.headers.set("cache-control", "public, max-age=120");
  return res;
}

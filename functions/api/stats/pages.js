// GET /api/stats/pages?days=N (1-60, default 14) → per-page daily counts + entry pages (aggregates only).
import { json } from "../../_lib.js";
import { ensure, today } from "./_db.js";
import { cached } from "./_cache.js";

export async function onRequestGet(ctx) {
  const { env, request } = ctx;
  if (!env.DB) return json({ ok: false, error: "not_configured" }, 503);
  return cached(ctx, 600, async () => {
  await ensure(env.DB);
  const n = Math.min(60, Math.max(1, parseInt(new URL(request.url).searchParams.get("days")) || 14));
  const { results } = await env.DB.prepare(
    `SELECT day, path, COUNT(*) AS users, SUM(views) AS views
     FROM page_hits WHERE day >= ? GROUP BY day, path ORDER BY day DESC, users DESC, views DESC`
  ).bind(today(n - 1)).all();
  // entry pages (first page of each visitor's day) — kept since the counter started, so it reaches back further
  const { results: entries } = await env.DB.prepare(
    `SELECT day, first_path AS path, COUNT(*) AS users
     FROM visits WHERE day >= ? AND first_path != '' GROUP BY day, first_path ORDER BY day DESC, users DESC`
  ).bind(today(n - 1)).all();
  return json({ ok: true, today: today(), rows: results, entries });
  });
}

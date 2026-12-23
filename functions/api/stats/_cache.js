// Edge cache for read-only stats endpoints. Pages Functions run on every request, so the browser
// cache-control alone did not stop each home-page view from re-running the D1 aggregates.
export async function cached(ctx, ttl, build) {
  const key = new Request(new URL(ctx.request.url).toString(), { method: "GET" });
  const hit = await caches.default.match(key);
  if (hit) return hit;
  const res = await build();
  if (res.status === 200) {
    res.headers.set("cache-control", `public, max-age=${ttl}`);
    ctx.waitUntil(caches.default.put(key, res.clone()));
  }
  return res;
}

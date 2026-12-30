// Old host → custom domain. daf-ai.pages.dev is blocked on some platforms (e.g. LinkedIn), so page
// views move to https://daf.tsemach.dev with a permanent redirect. /admin and /api stay reachable on the
// old host (the nightly job calls them there until its allow-list and Access app include the new domain).
// Preview deployments (<hash>.daf-ai.pages.dev) are not redirected.
const OLD = "daf-ai.pages.dev";
const NEW = "https://daf.tsemach.dev";

// Slide images (sl-*) and printed pages (tz-*) live in the R2 bucket bound as IMG. The address stays the site's own:
// readers behind Rimon / NetFree would lose the pictures if they came from another host. A file that is not in the
// bucket (or no binding yet) is served from the deployed files as before.
const IMG = /^\/((?:sl|tz)-[\w.-]+\.(webp|png))$/;
async function image(ctx, key, ext) {
  const { request, env } = ctx, cache = caches.default, id = new Request(new URL("/" + key, request.url));   // no query string: one copy per file
  const bare = r => request.method === "HEAD" ? new Response(null, r) : r;
  const fresh = r => { const t = request.headers.get("if-none-match"), e = r.headers.get("etag"); return t && e && t.replace(/^W\//, "") === e.replace(/^W\//, "") ? new Response(null, { status: 304, headers: r.headers }) : bare(r); };
  const hit = await cache.match(id); if (hit) return fresh(hit);
  const o = await env.IMG.get(key); if (!o) return null;
  const h = new Headers({ "Content-Type": ext === "png" ? "image/png" : "image/webp", "Cache-Control": "public, max-age=604800", ETag: o.httpEtag, "Content-Length": String(o.size), "X-Img": "r2" });
  const r = new Response(o.body, { headers: h });
  ctx.waitUntil(cache.put(id, r.clone()));
  return fresh(r);
}

export async function onRequest(ctx) {
  const { request, next, env } = ctx, url = new URL(request.url);
  if (url.hostname === OLD && (request.method === "GET" || request.method === "HEAD")
      && !url.pathname.startsWith("/admin") && !url.pathname.startsWith("/api/")) {
    return Response.redirect(NEW + url.pathname + url.search, 301);
  }
  const m = env.IMG && (request.method === "GET" || request.method === "HEAD") && IMG.exec(url.pathname);
  if (m) { try { const r = await image(ctx, m[1], m[2]); if (r) return r; } catch (e) { console.log("img", m[1], String(e)); } }
  const res = await next();
  // Pages change every night. "public" let filtering ISPs (Rimon, NetFree…) keep a shared copy and serve it
  // after we published a fix; pages are private to the browser and always revalidated.
  if ((res.headers.get("content-type") || "").startsWith("text/html")) {
    const r = new Response(res.body, res);
    r.headers.set("Cache-Control", "private, no-cache, must-revalidate");
    return r;
  }
  return res;
}

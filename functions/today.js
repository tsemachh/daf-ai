// GET /today → today's daf (Israel date). Used by the calendar reminder and the feature links.
import { dafFor, israelToday } from "./_daf.js";
export function onRequestGet({ request }) {
  const d = dafFor(israelToday());
  return new Response(null, { status: 302, headers: { location: new URL(`/${d.slug}/${d.daf}/`, request.url).href, "cache-control": "no-store" } });
}

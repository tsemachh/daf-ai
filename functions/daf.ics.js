// GET /daf.ics?t=HHMM → a calendar to subscribe to: one reminder a day with the daf's name and link, 60 days ahead.
// Times are floating (the reader's own clock). No events on Shabbat and Yom Tov; the day before names their dapim too.
import { dafFor, hebNum, israelToday, rest } from "./_daf.js";
const SITE = "https://daf.tsemach.dev", DAY = 864e5;
const ymd = (t) => new Date(t).toISOString().slice(0, 10).replace(/-/g, "");
const esc = (s) => s.replace(/([\\;,])/g, "\\$1").replace(/\n/g, "\\n");
function fold(line) {   // RFC 5545: at most 75 bytes a line, never inside a letter
  const E = new TextEncoder(); let out = "", n = 0;
  for (const c of line) { const b = E.encode(c).length; if (n + b > 73) { out += "\r\n "; n = 1; } out += c; n += b; }
  return out;
}
export function ics(t0, hhmm) {
  const name = (t) => { const d = dafFor(t); return `${d.he} ${hebNum(d.daf)}`; }, url = (t) => { const d = dafFor(t); return `${SITE}/${d.slug}/${d.daf}/`; };
  const L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//daf.tsemach.dev//Daf Yomi//HE", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
    "X-WR-CALNAME:הדף היומי — דף צמח", "REFRESH-INTERVAL;VALUE=DURATION:P1D", "X-PUBLISHED-TTL:P1D"];
  for (let i = 0; i < 60; i++) {
    const t = t0 + i * DAY; if (rest(t)) continue;
    const next = []; for (let k = t + DAY; rest(k); k += DAY) next.push(k);
    const text = [`${name(t)}: ${url(t)}`, ...next.map((k) => `${name(k)}: ${url(k)}`)].join("\n");
    L.push("BEGIN:VEVENT", `UID:${ymd(t)}@daf.tsemach.dev`, `DTSTAMP:${ymd(t0)}T000000Z`, `DTSTART:${ymd(t)}T${hhmm}00`, "DURATION:PT15M",
      "SUMMARY:" + esc(`הדף היומי: ${name(t)}` + (next.length ? ` · להכין: ${next.map(name).join(", ")}` : "")),
      "DESCRIPTION:" + esc(text), "URL:" + url(t), "TRANSP:TRANSPARENT",
      "BEGIN:VALARM", "ACTION:DISPLAY", "TRIGGER:PT0M", "DESCRIPTION:" + esc(`הדף היומי: ${name(t)}`), "END:VALARM", "END:VEVENT");
  }
  L.push("END:VCALENDAR");
  return L.map(fold).join("\r\n") + "\r\n";
}
export function onRequestGet({ request }) {
  const q = new URL(request.url).searchParams.get("t") || "", hhmm = /^([01]\d|2[0-3])[0-5]\d$/.test(q) ? q : "0700";
  return new Response(ics(israelToday(), hhmm), { headers: { "content-type": "text/calendar; charset=utf-8", "cache-control": "public, max-age=3600", "content-disposition": 'inline; filename="daf.ics"' } });
}

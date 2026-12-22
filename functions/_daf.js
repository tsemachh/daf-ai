// Daf Yomi by date, for the Functions (same table as tools/dafyomi.py; checked by tools/test_daf_js.py).
const M = [["ברכות","berachot",2,64],["שבת","shabbat",2,157],["עירובין","eruvin",2,105],["פסחים","pesachim",2,121],["שקלים","shekalim",2,22],["יומא","yoma",2,88],["סוכה","sukkah",2,56],["ביצה","beitzah",2,40],["ראש השנה","rosh-hashanah",2,35],["תענית","taanit",2,31],["מגילה","megillah",2,32],["מועד קטן","moed-katan",2,29],["חגיגה","chagigah",2,27],["יבמות","yevamot",2,122],["כתובות","ketubot",2,112],["נדרים","nedarim",2,91],["נזיר","nazir",2,66],["סוטה","sotah",2,49],["גיטין","gittin",2,90],["קידושין","kiddushin",2,82],["בבא קמא","bava-kamma",2,119],["בבא מציעא","bava-metzia",2,119],["בבא בתרא","bava-batra",2,176],["סנהדרין","sanhedrin",2,113],["מכות","makkot",2,24],["שבועות","shevuot",2,49],["עבודה זרה","avodah-zarah",2,76],["הוריות","horayot",2,14],["זבחים","zevachim",2,120],["מנחות","menachot",2,110],["חולין","chullin",2,142],["בכורות","bechorot",2,61],["ערכין","arachin",2,34],["תמורה","temurah",2,34],["כריתות","keritot",2,28],["מעילה","meilah",2,22],["קינים","kinnim",23,25],["תמיד","tamid",26,33],["מדות","middot",34,37],["נדה","niddah",2,73]];
const START = Date.UTC(2020, 0, 5), LEN = 2711;

/** t = UTC midnight of a civil date → {he, slug, daf} */
export function dafFor(t) {
  let n = (((Math.round((t - START) / 864e5)) % LEN) + LEN) % LEN;
  for (const [he, slug, a, b] of M) { const s = b - a + 1; if (n < s) return { he, slug, daf: a + n }; n -= s; }
}
export function hebNum(n) {
  const T = [[100, "ק"], [90, "צ"], [80, "פ"], [70, "ע"], [60, "ס"], [50, "נ"], [40, "מ"], [30, "ל"], [20, "כ"], [10, "י"]];
  let o = "";
  for (const [v, l] of T) while (n >= v) { if (v === 10 && (n === 15 || n === 16)) { o += n === 15 ? "טו" : "טז"; n = 0; break; } o += l; n -= v; }
  if (n) o += "אבגדהוזחט"[n - 1];
  return o.length > 1 ? o.slice(0, -1) + "״" + o.slice(-1) : o + "׳";
}
/** today's civil date in Israel, as UTC midnight */
export function israelToday(now = new Date()) {
  const [y, m, d] = new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Jerusalem" }).format(now).split("-").map(Number);
  return Date.UTC(y, m - 1, d);
}
const HF = new Intl.DateTimeFormat("en-u-ca-hebrew", { day: "numeric", month: "long", timeZone: "UTC" });
const YT = new Set(["1 Tishri", "2 Tishri", "10 Tishri", "15 Tishri", "22 Tishri", "15 Nisan", "21 Nisan", "6 Sivan"]);
/** Shabbat or Yom Tov (Israel) */
export function rest(t) { return new Date(t).getUTCDay() === 6 || YT.has(HF.format(new Date(t))); }

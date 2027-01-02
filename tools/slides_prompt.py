"""Print the NotebookLM slide-deck prompt for one daf (paste into "תיאור המצגת").
usage: python3 tools/slides_prompt.py <slug> <daf> [--js]   (--js: the makeDeck(...) line for tools/nlm_helpers.js)"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
slug, daf = sys.argv[1], sys.argv[2]
d = json.load(open(os.path.join(ROOT, "data", slug, f"{daf}.json"), encoding="utf8"))
def plan(s):   # slides by sugya length (Tsemach, 23/12/2026): ~1 per 5 steps, 1–4; a Mishnah opening the sugya gets its own slide
    st = s.get("steps") or []
    m = []
    for x in st:
        if x.get("tag") != "משנה": break
        m.append(re.sub("<[^>]+>", "", x.get("short", "")))
    m = m if len(m) > 1 else []
    n = max(1, int(len(st) / 5 + .5)) + bool(m)
    return min(4, n), m
rows, extra = [], []
for i, s in enumerate(d["sections"], 1):
    am = re.sub(r"\s*·.*", "", s.get("amud", "")).strip()
    rows.append(f"סוגיה {i}: {re.sub('<[^>]+>', '', s['title'])} ({am})")
    n, m = plan(s)
    extra.append(f"סוגיה {i} — {n} שקפים" if n > 1 else f"סוגיה {i} — שקף אחד")
    if m:
        extra[-1] += "; השקף הראשון הוא המשנה כולה: " + " / ".join(m)
if "--js" in sys.argv:   # sources: Sefaria pages are titled "<Name> 5a | …", our pages "<מסכת> ה׳ · …"
    sef = {"arachin": "Arakhin", "temurah": "Temurah", "keritot": "Keritot", "meilah": "Meilah", "kinnim": "Kinnim", "tamid": "Tamid",
           "middot": "Middot", "niddah": "Niddah", "berachot": "Berakhot", "sukkah": "Sukkah", "bechorot": "Bekhorot", "beitzah": "Beitzah", "shabbat": "Shabbat", "eruvin": "Eruvin", "pesachim": "Pesachim", "yoma": "Yoma", "rosh-hashanah": "Rosh Hashanah", "taanit": "Taanit", "megillah": "Megillah", "moed-katan": "Moed Katan", "chagigah": "Chagigah", "shekalim": "Jerusalem Talmud Shekalim"}[slug]
    j = lambda x: json.dumps(x, ensure_ascii=False)
    src = [f'{sef} {daf}a |', f'{sef} {daf}b |']
    if slug == 'shekalim':   # Yerushalmi: the sources are the halachot that the page's refs touch (Sefaria titles them "… 1:4 |")
        M = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site/static/yeru-shekalim.json'), encoding='utf-8'))['seg']
        hs = []
        for s_ in d['sections']:
            g = re.match(r'\w+\.(\d+)([ab])\.(\d+)(?:-(?:(\d+)([ab])\.)?(\d+))?$', s_.get('ref') or '')
            if not g: continue
            lo, hi = (int(g[1]), g[2], int(g[3])), (int(g[4] or g[1]), g[5] or g[2], int(g[6] or g[3]))
            hs += [x[0].rsplit('.', 1)[0] for am, L in M.items() for k, x in enumerate(L, 1) if lo <= (int(am[:-1]), am[-1], k) <= hi]
        src = [f'{sef} {h.replace(".", ":")} |' for h in dict.fromkeys(hs)]
    print(f"await makeDeck({j(src + [d.get('title', '') + ' ·'])}, {j(d.get('title', ''))}, {j([r.split(': ', 1)[1] for r in rows])}, true, {j(extra)})")
    sys.exit()
print(f"""מצגת למלמד על {d.get('title', '')} — רק לפי שלושת המקורות שנבחרו (הגמרא בספריא, עמוד א ו־ב, ודף החזרה שלנו).
עקוב בדיוק אחרי רשימת הסוגיות של הדף שלנו, באותו סדר ובאותם שמות:
{chr(10).join(rows)}
מספר השקפים לכל סוגיה, לפי אורכה (לא פחות):
{chr(10).join(extra)}
בשקפי הסוגיה מופיעים כל השלבים העיקריים שבדף שלנו, לפי הסדר. כותרת כל שקף: "סוגיה N: שם". בראש השקף ציטוט קצר מהגמרא, ומתחתיו הסבר בעברית פשוטה.
שמות החכמים בדיוק כמו בגמרא. שום דבר מחוץ לגמרא, רש״י והדף שלנו. בלי טבלאות עמוסות טקסט. שקף סיכום אחד בסוף.
תרשימים זורמים מימין לשמאל: מתחילים בימין, החצים מימין לשמאל, מספור השלבים מימין לשמאל.
איורים: תרשימים, חצים, אייקונים וטקסט. לעולם לא דמויות לא לבושות או ציורי אנטומיה. אנשים רק בלבוש צנוע.
חכם מצויר רק כשהוא צד בסוגיה ושמו כתוב לידו — כרב: טלית או כיפה/מצנפת, זקן, לבוש של תלמיד חכם. בלי רבנים דקורטיביים.
כל חולק בסוגיה מקבל דמות אחת וצבע אחד קבועים, וחוזר בהם בכל שקפי הסוגיה והמצגת (כרטיס, חץ, כותרת) — בלי להחליף דמות או צבע באמצע.
רקע: קלף חלק ונקי. בלי מטבעות בכלל, בלי פסלים, בלי דיוקנאות ובלי דמויות רומיות או יווניות — גם לא ברקע.
בסוגיות של צניעות או איברי גוף כתוב על השקף רק תוכן ענייני קצר, בלי שום איור, ואל תעתיק את ההוראה הזו לשקף.
בדוק שכל דין משויך לחלק הנכון במשנה ולחכם הנכון, בדיוק כמו בדף שלנו.
המצגת כולה על {d.get('title', '')} בלבד: אם כותבים שם מסכת או דף בתגית או בכותרת, כותבים רק "{d.get('title', '')}", בלי שם של מסכת או ספר אחר.
קושיה שנשארה בגמרא בקשיא או בתיקו — לכתוב כך, ולא להציג תירוץ שלא נאמר.""")

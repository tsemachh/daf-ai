"""Site-level pages built around the dapim: /dapim/ (what is in the site, by seder), /experiments/, /reminder/,
/features/ (everything the site can do; the same list feeds the daily tip in progress.js), and the "a shiur on this
daf" row at the end of a daf page. Uses the build module `B` for the page shell, like rambam.py."""
import json
import os

SEDARIM = [("זרעים", 0), ("מועד", 1), ("נשים", 13), ("נזיקין", 20), ("קדשים", 28), ("טהרות", 39)]   # first index in dafyomi.MASECHTOT

# Every ability of the site worth knowing. t = name, x = one line, h = where (/today = today's daf), g = group.
FEATURES = [
    # order = the owner's priority; the daily tip follows it
    {"g": "בתוך הסוגיה", "i": "📖", "t": "הגמרא לצד ההסבר", "x": "כפתור ״גמרא״ (בראש הדף, או ב־☰ שבצד) פותח את לשון הגמרא, והשורה המסומנת עוקבת אחרי הקריאה. אפשר לעבור לצורת הדף (בטלפון: ב־☰). בטלפון ⇅ מעביר את הגמרא לראש המסך וההסבר מתחתיה; במחשב גוררים את המחיצה לרוחב שנוח לכם, ומחליפים צדדים (⇄).", "h": "/today"},
    {"g": "בתוך הסוגיה", "i": "📜", "t": "צורת הדף", "x": "רואים איפה הסוגיה בדף המודפס. המספר והצבע זהים לאלה שעל כפתור ״צורת הדף״ בסוגיה.", "h": "/today"},
    {"g": "בתוך הסוגיה", "i": "👆", "t": "הקשה על ציטוט או על מילה מסומנת", "x": "ציטוט פותח את שטיינזלץ ורש״י; שם או מונח מסביר מי זה ומה זה.", "h": "/today"},
    {"g": "בתוך הסוגיה", "i": "🔍", "t": "מורחב או תמצית", "x": "ב״מורחב״ שורת הגמרא מופיעה מתחת לכל שלב; ב״תמצית״ נשארים עיקרי הדברים. בוחרים ב־⚙.", "h": "/today"},
    {"g": "חזרה", "i": "🔁", "t": "חזרה מרווחת", "x": "שאלה שטעיתם בה חוזרת אחרי יום, ואחר כך אחרי 3, 7, 21 ו־60 ימים.", "h": "/review/"},
    {"g": "חזרה", "i": "✎", "t": "שאלות לטווח דפים", "x": "בוחרים מסכת ומדף עד דף, ועונים על כל שאלות ההבנה ברצף.", "h": "/review/?range"},
    {"g": "מעקב", "i": "☁", "t": "אותה נקודה בכל מכשיר", "x": "כניסה עם Google שומרת את ההתקדמות בטלפון ובמחשב.", "h": "/"},
    {"g": "בתוך הסוגיה", "i": "❔", "t": "שאלה על הסוגיה", "x": "כותבים מה לא ברור ומקבלים תשובת AI מתוך הדף. להלכה למעשה שואלים רב.", "h": "/today"},
    {"g": "חזרה", "i": "📊", "t": "מצגת לדף", "x": "כל הסוגיות בתרשימים: חזרה של כמה דקות, או הקרנה בשיעור.", "h": "/aids/#sl"},
    {"g": "מעקב", "i": "🔖", "t": "ללמוד אחר כך", "x": "מסמנים סוגיה בסימנייה, והיא מחכה לכם בדף הבית.", "h": "/today"},
    {"g": "מעקב", "i": "🔔", "t": "תזכורת יומית ביומן", "x": "אירוע יומי ביומן שלכם, עם קישור לדף היום.", "h": "/reminder/"},
    {"g": "חזרה", "i": "🗓", "t": "חזרה שבועית", "x": "עשר שאלות מהדפים שלמדתם השבוע, לקראת שבת.", "h": "/review/?week"},
    {"g": "עוד באתר", "i": "✉", "t": "הערה מתוך הסוגיה", "x": "משהו לא מדויק או חסר? כל הערה נבדקת, ומה שצריך מתקנים.", "h": "/notes/"},
    {"g": "בתוך הסוגיה", "i": "📖", "t": "קהתי על המשנה", "x": "בסוגיה שיש בה משנה, קישור לביאור קהתי בספריא.", "h": "/today"},
    {"g": "בתוך הסוגיה", "i": "🔊", "t": "הקראה", "x": "האתר מקריא את הסוגיה בקול.", "h": "/today"},
    {"g": "מעקב", "i": "✈", "t": "לימוד בלי חיבור", "x": "דפים שכבר פתחתם זמינים גם בלי אינטרנט.", "h": "/offline/"},
    {"g": "עוד באתר", "i": "🧩", "t": "כל העזרים במקום אחד", "x": "איורים, טבלאות, חשבונות ומצגות מכל הדפים, עם סינון.", "h": "/aids/"},
    {"g": "עוד באתר", "i": "📚", "t": "מה יש באתר", "x": "כמה דפים יש מכל מסכת ומכל סדר, ומה עוד בדרך.", "h": "/dapim/"},
    {"g": "עוד באתר", "i": "🧪", "t": "ניסויים", "x": "הלכות תשובה לרמב״ם, ודף עיון בדרך העיון התוניסאי.", "h": "/experiments/"},
    {"g": "חזרה", "i": "🙈", "t": "חברותא", "x": "התשובות מוסתרות: מנסים לענות לבד, ואז מקישים כדי לגלות.", "h": "/today"},
    {"g": "בתוך הסוגיה", "i": "🌳", "t": "תצוגת עץ", "x": "כל שלב מוזח תחת השלב שעליו הוא עונה.", "h": "/today"},
]


def tips_json(B):
    return B.jscript([{k: f[k] for k in ("i", "t", "x", "h")} for f in FEATURES], id="tips")


_SH = None


def shiur_row(B, slug, daf):
    """End of a daf page: a recorded shiur on this daf. The MDY one is shown from the day of the daf (its page does not exist before)."""
    global _SH
    if _SH is None:
        _SH = json.load(open(os.path.join(B.ROOT, "data", "shiurim.json"), encoding="utf8"))
    out = []
    pid = _SH["sinai"].get(slug, {}).get(str(daf))
    if pid:
        out.append(f'<a href="https://www.sinai.org.il/?p={pid}" target="_blank" rel="noopener" data-external="1">הרב אורי בריליאנט <small>(אתר סיני)</small></a>')
    ms, y = _SH["mdy"].get(slug), B.yomi_date(slug, daf)
    if ms and y:
        out.append(f'<a href="https://mdydaf.com/daf/he/{ms}/{daf}" target="_blank" rel="noopener" data-external="1" data-from="{y}">הרב אלי סטפנסקי <small>(MDY)</small></a>')
    if not out:
        return ""
    return (f'<p class="shiur"><b>🎧 שיעור על הדף:</b> {" ".join(out)}</p>'
            "<script>(function(){var p=document.currentScript.previousElementSibling,n=new Date(),t=n.getFullYear()+'-'+('0'+(n.getMonth()+1)).slice(-2)+'-'+('0'+n.getDate()).slice(-2);"
            "p.querySelectorAll('[data-from]').forEach(function(a){if(a.dataset.from>t)a.remove()});if(!p.querySelector('a'))p.remove()})();</script>")


def shell(B, eyebrow, h1, thesis, inner, title, desc, path):
    body = (f'<div class="wrap" id="app"><section><a class="back" href="../">→ דף הבית</a><header><div class="eyebrow">{eyebrow}</div>'
            f'<h1>{h1}</h1><p class="thesis">{thesis}</p></header>{inner}<footer>{B.FOOT}</footer></section></div>'
            f'{B.catalog_json()}<script src="../progress.js" defer></script>')
    out = os.path.join(B.DIST, path)
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "index.html"), "w", encoding="utf8").write(
        B.page(f"{title} · {B.SITE_TITLE}", body, desc, depth=1, canonical=f"{B.SITE_URL}/{path}/"))


def runs(ns):
    r = []
    for n in sorted(ns):
        if r and r[-1][1] == n - 1:
            r[-1][1] = n
        else:
            r.append([n, n])
    return r


def dapim(B):
    M = B.dafyomi.MASECHTOT
    have, decks = {}, {}
    for (s, n), d in B.DAFS.items():
        have.setdefault(s, set()).add(n)
        if (d.get("slides") or {}).get("g"):
            decks[s] = decks.get(s, 0) + 1
    tot = sum(l - f + 1 for *_, f, l in M)
    got = sum(map(len, have.values()))
    full = [he for he, _, s, f, l in M if len(have.get(s, ())) >= l - f + 1]
    pct = lambda a, b: round(100 * a / b) if a < b else 100
    bar = lambda a, b: f'<span class="pg-bar"><i style="width:{max(1 if a else 0, pct(a, b))}%"></i></span>'
    out = [f'<div class="dp-all"><b>{got:,}</b> מתוך {tot:,} דפים בש״ס · {pct(got, tot)}%{bar(got, tot)}'
           f'<p class="pg-hint">{len(full)} מסכתות שלמות · {sum(decks.values()):,} דפים עם מצגת · דפים חדשים נוספים כל לילה</p></div>']
    for i, (sd, a) in enumerate(SEDARIM):
        ms = M[a:SEDARIM[i + 1][1] if i + 1 < len(SEDARIM) else None]
        st, sg = sum(l - f + 1 for *_, f, l in ms), sum(len(have.get(s, ())) for _, _, s, _, _ in ms)
        rows = []
        for he, _, s, f, l in ms:
            t, h = l - f + 1, have.get(s, set())
            if not h:
                continue
            miss = "✓ המסכת שלמה" if len(h) >= t else "יש: " + ", ".join(
                f'<a href="../{s}/{x}/">{B.heb_num(x)}</a>' + (f'–<a href="../{s}/{y}/">{B.heb_num(y)}</a>' if y > x else "") for x, y in runs(h))
            dk = "" if not decks.get(s) else " · מצגת אחת" if decks[s] == 1 else f" · {decks[s]} מצגות"
            rows.append(f'<li><div class="dp-h"><a href="../{s}/">{he}</a><span>{len(h)} / {t}</span></div>{bar(len(h), t)}'
                        f'<p class="pg-hint">{miss}{dk}<span class="dp-me" data-dp="{s}" data-f="{f}" data-l="{l}"></span></p></li>')
        rest = [he for he, _, s, _, _ in ms if not have.get(s)]
        out.append(f'<section class="dp-sd"><h2>סדר {sd} <small>{sg} / {st} דפים</small></h2>'
                   + (f'<ul>{"".join(rows)}</ul>' if rows else "")
                   + (f'<p class="pg-hint">עוד לא התחלנו: {", ".join(rest)}</p>' if rest else "") + "</section>")
    out.append('<p class="about-link"><a class="back" href="../stats/">נתוני ביקורים</a> <a class="back" href="../changes/">מה נוסף בכל יום</a></p>')
    shell(B, "מה יש באתר", "הדפים לפי סדר ומסכת", "כמה דפים כבר מוכנים מכל מסכת, ואיך אנחנו מתקדמים לכל הש״ס.", "".join(out),
          "הדפים לפי סדר ומסכת", "כמה דפי חזרה ולימוד יש באתר מכל מסכת ומכל סדר", "dapim")


def experiments(B):
    c = lambda href, h, p, go: f'<a class="ft-c" href="{href}"><b>{h}</b><span>{p}</span><em>{go} ←</em></a>'
    iy = "".join(c(f"../{s}/{n}/iyun/", f'🔍 עיון תוניסאי · {B.BOUNDS[s][0]} {B.heb_num(n)}',
                   f'סוגיה אחת לעומק: {B.esc(v["sugya"])}. פיסוק, ״מה הוקשה לרש״י״, פירוק התוספות ופנקס חידושים שנשמר אצלכם.', "לדף העיון")
                 for (s, n), v in sorted(B.IYUN.items()))
    lab = "".join(c(f"../lab/{s}/{n}/", f'⚖ השוואת גרסאות · {B.esc(e["title"])}', "אותו דף שכתבו מודלים שונים, זה לצד זה, ואפשר להצביע מה עזר יותר.", "להשוואה")
                  for (s, n), e in sorted(B.LAB.items()))
    shell(B, "ניסויים", "דרכי לימוד שאנחנו מנסים", "לא הדף היומי הרגיל. ספרו לנו מה עזר, וכך נדע במה להמשיך.",
          '<div class="ft-g">' + c("../rambam/teshuva/1/", "📘 הלכות תשובה, פרק א׳: הלכה אחר הלכה ⭐", "הגרסה המומלצת. לשון הרמב״ם קטע אחר קטע, וההסבר מיד אחריו.", "ללימוד")
          + c("../rambam/teshuva/1/a/", "📘 הלכות תשובה, פרק א׳: לפי נושאים", "אותו פרק, מחולק לנושאים ולשלבים כמו דף גמרא. מה נוח לכם יותר?", "ללימוד")
          + c("../rambam/teshuva/", "📘 הלכות תשובה: כל עשרת הפרקים", "כל הפרקים לפי נושאים, עם עזרים ושאלות חשיבה בסוף כל פרק.", "לכל הפרקים")
          + iy + lab + '</div><p class="about-link"><a class="back" href="#contact" data-contact>✉ מה דעתכם?</a></p>' + B.CONTACT_JS,
          "ניסויים", "הלכות תשובה לרמב״ם, דף עיון בדרך העיון התוניסאי והשוואת גרסאות", "experiments")


def features(B):
    gs = []
    for f in FEATURES:
        if f["g"] not in gs:
            gs.append(f["g"])
    inner = "".join(f'<h2 class="sec-h">{g}</h2><div class="ft-g">' + "".join(
        f'<a class="ft-c" href="{f["h"]}"><b>{f["i"]} {f["t"]}</b><span>{f["x"]}</span></a>' for f in FEATURES if f["g"] == g) + "</div>" for g in gs)
    inner += ('<label class="ft-tip"><input type="checkbox" id="tip-on" checked> להציג טיפ קצר אחד ביום</label>'
              "<script>(function(){var c=document.getElementById('tip-on');try{c.checked=localStorage.getItem('tip-off')!=='1'}catch(e){}"
              "c.onchange=function(){try{c.checked?localStorage.removeItem('tip-off'):localStorage.setItem('tip-off','1')}catch(e){}}})();</script>")
    shell(B, "כדאי להכיר", "מה אפשר לעשות באתר", "כל היכולות במקום אחד. הקישו כדי להגיע אליהן.", inner, "כל היכולות", "כל מה שאפשר לעשות באתר דף צמח", "features")


REMIND = """<div class="rm">
<label>באיזו שעה? <input type="time" id="rm-t" value="07:00" step="300"></label>
<a class="btn rm-b" id="rm-g" target="_blank" rel="noopener" href="#">הוספה ליומן Google</a>
<a class="btn rm-b" id="rm-i" href="#">הוספה ליומן של iPhone, Mac או Outlook</a>
<p class="pg-hint">ביומן Google נוסף אירוע קבוע אחד, בכל יום חוץ משבת, והקישור שבו מוביל תמיד לדף של אותו יום. לוחצים ״שמירה״ וזהו.</p>
<p class="pg-hint">ביומנים האחרים זה מנוי: כל יום מופיע בו שם הדף עם קישור, ובשבת וביום טוב אין תזכורת. אם היומן שואל על התראות, השאירו אותן פעילות.</p>
<p class="pg-hint">אין הרשמה, ואיננו מקבלים שום פרט מהיומן. כדי להפסיק מוחקים את האירוע או את המנוי.</p></div>
<script>(function(){var t=document.getElementById('rm-t'),g=document.getElementById('rm-g'),i=document.getElementById('rm-i');
try{t.value=localStorage.getItem('rm-t')||t.value}catch(e){}
function p(n){return ('0'+n).slice(-2)}
function upd(){var v=(t.value||'07:00').split(':'),d=new Date();d.setDate(d.getDate()+1);if(d.getDay()===6)d.setDate(d.getDate()+1);
var e=new Date(d.getFullYear(),d.getMonth(),d.getDate(),+v[0],+v[1]+15),f=function(x,h,m){return x.getFullYear()+p(x.getMonth()+1)+p(x.getDate())+'T'+p(h)+p(m)+'00'};
var tz='Asia/Jerusalem';try{tz=Intl.DateTimeFormat().resolvedOptions().timeZone||tz}catch(e2){}
var q={action:'TEMPLATE',text:'הדף היומי — דף צמח',details:'הדף של היום: https://daf.tsemach.dev/today',dates:f(d,+v[0],+v[1])+'/'+f(e,e.getHours(),e.getMinutes()),ctz:tz,recur:'RRULE:FREQ=WEEKLY;BYDAY=SU,MO,TU,WE,TH,FR'};
g.href='https://calendar.google.com/calendar/render?'+Object.keys(q).map(function(k){return k+'='+encodeURIComponent(q[k])}).join('&');
i.href='webcal://'+location.host+'/daf.ics?t='+v[0]+v[1];try{localStorage.setItem('rm-t',t.value)}catch(e3){}}
t.addEventListener('input',upd);upd();})();</script>"""


def build_all(B):
    dapim(B)
    experiments(B)
    features(B)
    shell(B, "תזכורת יומית", "הדף היומי ביומן שלכם", "תזכורת אחת ביום, עם קישור ישר לדף.", REMIND, "תזכורת יומית", "תזכורת יומית לדף היומי ביומן Google, iPhone או Outlook", "reminder")

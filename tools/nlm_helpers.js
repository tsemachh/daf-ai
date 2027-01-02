// Paste into the NotebookLM notebook tab (Claude in Chrome javascript_tool) once per page load.
// Then for each daf paste the line printed by `python3 tools/slides_prompt.py <slug> <daf> --js`, i.e.
//   await makeDeck(['Arakhin 5a |','Arakhin 5b |','ערכין ה׳ ·'], 'ערכין ה׳', [<sugya rows>], true)
// Call ONE makeDeck per javascript_tool call (a batch in one call hits the 45s tool timeout).
// It opens Studio → מצגת, picks exactly those 3 sources, fills the prompt and presses "ליצירה" (false = fill only).
window.sleep = ms => new Promise(r => setTimeout(r, ms));
window.norm = s => (s || '').replace(/[‎‏‪-‮]/g, '').trim().replace(/^[a-z_]+\s+/, '').replace(/\s+/g, ' ');
window.btn = (root, re) => [...root.querySelectorAll('button,[role=button]')].find(b => re.test(norm(b.innerText || b.getAttribute('aria-label'))));
window.rowLabel = c => { let e = c; for (let i = 0; i < 8 && e; i++) { e = e.parentElement; const t = (e.innerText || '').trim(); if (t && t.length < 120) return t.split('\n').filter(Boolean).pop(); } return '' };
window.pickDlg = async function (want) {
  const ov = document.querySelector('.cdk-overlay-container'); let cbs = [...ov.querySelectorAll('input[type=checkbox]')];
  const all = cbs.find(c => /בחירת כל/.test(rowLabel(c)));   // clear all in one click first (26/12: unticking ~290 one by one took minutes)
  if (all) { if (!all.checked) { all.click(); await sleep(300); } all.click(); await sleep(500); cbs = [...ov.querySelectorAll('input[type=checkbox]')]; }
  for (const c of cbs) { const l = rowLabel(c); if (/בחירת כל/.test(l)) continue; const w = want.some(x => l.startsWith(x));
    if (c.checked !== w) { c.click(); await sleep(40); } }
  return cbs.filter(c => c.checked).map(rowLabel);
};
window.setPrompt = function (txt) {
  const ta = document.querySelector('.cdk-overlay-container textarea');
  Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set.call(ta, txt);
  ta.dispatchEvent(new Event('input', { bubbles: true })); ta.dispatchEvent(new Event('change', { bubbles: true })); return ta.value.length;
};
window.TAIL = `בשקפי הסוגיה מופיעים כל השלבים העיקריים שבדף שלנו, לפי הסדר. כותרת כל שקף: "סוגיה N: שם". בראש השקף ציטוט קצר מהגמרא, ומתחתיו הסבר בעברית פשוטה.
שמות החכמים בדיוק כמו בגמרא. שום דבר מחוץ לגמרא, רש״י והדף שלנו. בלי טבלאות עמוסות טקסט. שקף סיכום אחד בסוף.
תרשימים זורמים מימין לשמאל: מתחילים בימין, החצים מימין לשמאל, מספור השלבים מימין לשמאל.
איורים: תרשימים, חצים, אייקונים וטקסט. לעולם לא דמויות לא לבושות או ציורי אנטומיה. אנשים רק בלבוש צנוע.
חכם מצויר רק כשהוא צד בסוגיה ושמו כתוב לידו — כרב: טלית או כיפה/מצנפת, זקן, לבוש של תלמיד חכם. בלי רבנים דקורטיביים. בלי הילה או זוהר סביב דמות; את אליהו הנביא, נביאים ונזירים לא מציירים.
כל חולק בסוגיה מקבל דמות אחת וצבע אחד קבועים, וחוזר בהם בכל שקפי הסוגיה והמצגת (כרטיס, חץ, כותרת) — בלי להחליף דמות או צבע באמצע.
רקע: קלף חלק ונקי. בלי מטבעות בכלל, בלי פסלים, בלי דיוקנאות ובלי דמויות רומיות או יווניות — גם לא ברקע.
בסוגיות של צניעות או איברי גוף כתוב על השקף רק תוכן ענייני קצר, בלי שום איור, ואל תעתיק את ההוראה הזו לשקף.
בדוק שכל דין משויך לחלק הנכון במשנה ולחכם הנכון, בדיוק כמו בדף שלנו.`;
// extra = slide count per sugya, from tools/slides_prompt.py --js (rule of 23/12/2026: by sugya length, the Mishnah on its own slide)
window.mk = (title, rows, extra) => `מצגת למלמד על ${title} — רק לפי שלושת המקורות שנבחרו (הגמרא בספריא, עמוד א ו־ב, ודף החזרה שלנו).
עקוב בדיוק אחרי רשימת הסוגיות של הדף שלנו, באותו סדר ובאותם שמות:
${rows.map((r, i) => 'סוגיה ' + (i + 1) + ': ' + r).join('\n')}
מספר השקפים לכל סוגיה, לפי אורכה (לא פחות):
${extra.join('\n')}
${TAIL}
המצגת כולה על ${title} בלבד: אם כותבים שם מסכת או דף בתגית או בכותרת, כותבים רק "${title}", בלי שם של מסכת או ספר אחר.
קושיה שנשארה בגמרא בקשיא או בתיקו — לכתוב כך, ולא להציג תירוץ שלא נאמר.`;
// Shekalim is Yerushalmi: other sources, and no Rashi
window.mk0 = window.mk; window.mk = (t, r, x) => /^שקלים /.test(t) ? mk0(t, r, x).replace('רק לפי שלושת המקורות שנבחרו (הגמרא בספריא, עמוד א ו־ב, ודף החזרה שלנו)', 'רק לפי המקורות שנבחרו (התלמוד הירושלמי בספריא ודף החזרה שלנו). ההיקף הוא בדיוק מה שבדף החזרה שלנו, לא כל ההלכה שבספריא')
  .replace('שום דבר מחוץ לגמרא, רש״י והדף שלנו', 'שום דבר מחוץ לגמרא ולדף שלנו. אין רש״י על מסכת זו: המפרשים הם שטיינזלץ, קרבן העדה ופני משה, ורק כפי שהם מובאים בדף שלנו') : mk0(t, r, x);
window.makeDeck = async function (srcs, title, rows, go, extra) {
  if (!Array.isArray(extra) || extra.length !== rows.length) return 'no slide counts: use the line from slides_prompt.py --js';
  const tile = btn(document, /^מצגת$/); if (!tile) return 'no tile'; tile.click(); await sleep(1500);
  const ov = document.querySelector('.cdk-overlay-container');
  const sb = btn(ov, /^\d+ מקורות/); if (!sb) return 'no sources btn'; sb.click(); await sleep(1200);
  const picked = await pickDlg(srcs); await sleep(300);
  const ok = btn(ov, /^אישור$/); if (!ok) return 'no ok'; ok.click(); await sleep(1000);
  const n = setPrompt(mk(title, rows, extra)); await sleep(300);
  let how = 'filled';   // out of quota → only "יצירה בהמשך": NotebookLM builds it later (hours); check studio() before re-running a daf
  if (go) { const g = btn(ov, /^ל?יצירה$/) || btn(ov, /^ל?יצירה בהמשך$/); if (!g) return 'no create'; how = norm(g.innerText); g.click(); await sleep(1500); }
  return { picked, n, how };
};
// Studio list / download helpers:
//   studio()                       → titles of decks in Studio (and "generating" rows)
//   rectOf(title)                  → scrolls that deck row into view, returns [x,y]; then click its ⋮ at (70,y) with the computer tool
//   pdfItem()                      → in the open ⋮ menu, clicks "הורדת מסמך PDF" (file lands in ~/Downloads)
window.studio = () => { const out = []; document.querySelectorAll('*').forEach(e => { if (e.children.length === 0) { const t = norm(e.textContent); if (/מקורות · |יוצרת את המצגת/.test(t)) out.push(norm(e.parentElement.parentElement.innerText).slice(0, 90)); } }); return [...new Set(out)] };
window.rectOf = t => { let leaf = null; document.querySelectorAll('*').forEach(e => { if (!leaf && e.children.length === 0 && norm(e.textContent) === t) leaf = e; }); if (!leaf) return null; leaf.scrollIntoView({ block: 'center' }); const r = leaf.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top + r.height / 2)] };
window.pdfItem = () => { const it = [...document.querySelectorAll('.cdk-overlay-container [role=menuitem]')].find(x => /PDF/.test(x.innerText)); if (it) { it.click(); return 'ok' } return 'none' };
'ok';

window.mkR=(title,rows)=>`מצגת לתלמידי כיתה ט׳ על ${title} — רק לפי המקורות שנבחרו (לשון הרמב״ם בספריא ודף הלימוד שלנו).
עקוב בדיוק אחרי רשימת הנושאים של דף הלימוד שלנו, באותו סדר ובאותם שמות:
${rows.map((r,i)=>'נושא '+(i+1)+': '+r).join('\n')}
לכל נושא 1–2 שקפים. כותרת כל שקף: "נושא N: שם". בראש השקף ציטוט קצר מלשון הרמב״ם, ומתחתיו הסבר בעברית פשוטה וברורה לבני נוער.
תרשימים, טבלאות קטנות וחצים מימין לשמאל. שקף סיכום אחד בסוף ושקף אחד של "שאלה למחשבה".
איורים: תרשימים, אייקונים וטקסט. אנשים רק בלבוש צנוע. בלי מטבעות, פסלים ודיוקנאות. רקע נקי.
שום דבר מחוץ לרמב״ם ולדף שלנו.`;
window.makeDeckR=async function(srcs,title,rows){ const tile=btn(document,/^מצגת$/); tile.click(); await sleep(1500);
 const ov=document.querySelector('.cdk-overlay-container'); btn(ov,/^\d+ מקורות/).click(); await sleep(1200);
 const picked=await pickDlg(srcs); await sleep(300); btn(ov,/^אישור$/).click(); await sleep(1000);
 const n=setPrompt(mkR(title,rows)); await sleep(300); const g=btn(ov,/^ל?יצירה$/)||btn(ov,/^ל?יצירה בהמשך$/); const how=norm(g.innerText); g.click(); await sleep(1500); return {picked,n,how}; };
// English UI (shefing account): same arguments as makeDeck. Sets עברית, picks exactly srcs.
window.makeDeckEn = async function (srcs, title, rows, go, extra) {
  if (!Array.isArray(extra) || extra.length !== rows.length) return 'no slide counts: use the line from slides_prompt.py --js';
  const T = b => (b.innerText || '').replace(/\s+/g, ' ').trim(), B = (r, re) => [...r.querySelectorAll('button,[role=button]')].find(b => re.test(T(b)));
  const tile = B(document, /Slide Deck$/); if (!tile) return 'no tile'; tile.click(); await sleep(1800);
  const ov = document.querySelector('.cdk-overlay-container');
  const sb = B(ov, /\d+ sources?$/); if (!sb) return 'no sources btn'; sb.click(); await sleep(1500);
  const cbs = [...ov.querySelectorAll('input[type=checkbox]')].filter(c => !/Select all/.test(rowLabel(c)));
  for (const c of cbs) { const w = srcs.some(x => rowLabel(c).startsWith(x)); if (c.checked !== w) { c.click(); await sleep(60); } }
  const picked = cbs.filter(c => c.checked).map(rowLabel); if (picked.length !== srcs.length) return { err: 'sources', picked };
  B(ov, /^Confirm$/).click(); await sleep(1200);
  if (!B(ov, /עברית/)) {
    B(ov, /English$/).click(); await sleep(1000);
    const o = [...ov.querySelectorAll('*')].find(x => x.children.length === 0 && /^עברית/.test(x.textContent.trim())); if (!o) return 'no hebrew';
    o.scrollIntoView({ block: 'center' }); await sleep(300); o.click(); await sleep(1000);
  }
  const lang = !!B(ov, /עברית/); if (!lang) return 'language not set';
  const n = setPrompt(mk(title, rows, extra));
  await sleep(400); const cnt = T(B(ov, /\d+ sources?$/));
  if (go) { const g = B(ov, /^Generate/); if (!g || g.disabled) return { err: 'no generate', picked, foot: ov.innerText.slice(-200) }; g.click(); await sleep(2500); }
  return { picked: picked.length, cnt, n, lang, open: !!ov.querySelector('textarea') };
};
// studio()/titles() merge identical lines: several "המערכת יוצרת" rows show as one, so count sends by RES, not by the list.
// titles() → the Studio list, newest first. await om(title,[x,y]) opens that deck's ⋮ menu and returns "title x,y" of its PDF item;
// then one real click there downloads it (throws if the item is not at the expected spot). Rows in the middle of the list: 162,134.
window.titles = () => studio().map(x => x.replace(/^עוד לא קראתי /, '').replace(/\s*\d+ מקורות.*/, '').slice(0, 60));
window.om = async function (t, exp) {
  document.querySelector('.cdk-overlay-backdrop')?.click(); await sleep(300);
  const leaf = [...document.querySelectorAll('*')].find(e => e.children.length === 0 && norm(e.textContent) === t && e.getBoundingClientRect().right < 400 && e.getBoundingClientRect().width);
  if (!leaf) throw 'no row ' + t; leaf.scrollIntoView({ block: 'center' }); await sleep(400);
  let e = leaf, b = null; for (let i = 0; i < 9 && !b; i++) { e = e.parentElement; b = [...e.querySelectorAll('button')].find(x => /more_vert/.test(x.innerText) && x.getBoundingClientRect().right < 400); }
  b.click(); await sleep(900);
  const r = [...document.querySelectorAll('.cdk-overlay-container [role=menuitem]')].find(x => /PDF/.test(x.innerText)).getBoundingClientRect();
  const p = [Math.round(r.left + r.width / 2), Math.round(r.top + r.height / 2)];
  if (exp && (Math.abs(p[0] - exp[0]) > 12 || Math.abs(p[1] - exp[1]) > 10)) { document.querySelector('.cdk-overlay-backdrop')?.click(); throw 'moved ' + t + ' ' + p; }
  return t + ' ' + p;
};
// sendLoop(Q, from): sends the queue rows one by one, results in RES; stops at the limit or when a source is missing. Don't await it; poll RES
// (keep polling: a background tab is throttled).
window.RES = [];
window.sendLoop = async function (Q, from) {
  window.RUN = true;
  for (let i = from || 0; i < Q.length; i++) {
    document.querySelector('.cdk-overlay-backdrop')?.click(); await sleep(600); let r;
    try { r = await makeDeck(Q[i][1], Q[i][2], Q[i][3], true, Q[i][5]); } catch (e) { r = 'err ' + e; }
    RES.push([Q[i][0], typeof r === 'string' ? r : r.how + ' ' + r.picked.length]);
    if (typeof r === 'string' || r.picked.length < Q[i][1].length) break; await sleep(3000);
  }
  window.RUN = false;
};
// addSrc([url…]) adds website sources (≤ 60 at a time; they load for up to a minute); srcs() → the labels of all sources; cnt([label…]) → how many sources match each
window.addSrc = async function (urls) {
  const dlg = () => [...document.querySelectorAll('.cdk-overlay-container')].pop();
  [...document.querySelectorAll('button')].find(b => /הוספת מקורות/.test((b.innerText || '') + (b.getAttribute('aria-label') || '')))?.click(); await sleep(1800);
  [...dlg().querySelectorAll('button')].find(b => /אתרים/.test(b.innerText)).click(); await sleep(1300);
  const ta = dlg().querySelector('textarea:not([placeholder*="חיפוש"])'); Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set.call(ta, urls.join('\n')); ta.dispatchEvent(new Event('input', { bubbles: true })); await sleep(700);
  const ins = [...dlg().querySelectorAll('button')].find(b => /^הוספה/.test(norm(b.innerText))); if (!ins || ins.disabled) return 'no add'; ins.click(); await sleep(15000); return 'added';
};
window.srcs = () => [...document.querySelectorAll('input[type=checkbox]')].map(rowLabel);
window.cnt = ls => ls.map(l => srcs().filter(x => x.includes(l)).length).join(',');

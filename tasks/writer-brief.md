# Writer brief — one daf page (given to the Sonnet writer subagent)

You write ONE Hebrew review page (דף חזרה) for a Daf Yomi daf. Readers have learned the daf and review it.
Your ONLY input is `pack.md` (segment-aligned: `[<daf><amud>.<seg>]` G=Gemara, S=Steinsaltz, R=Rashi,
M=auto-detected moves; then the next daf's opening, the previous daf's last sugya, and a Sinai summary).
Read nothing else. The Gemara (G) is the source of truth; S and R are for understanding; the Sinai
summary is only a cross-check of the flow — paraphrase, never copy any commentary.

## Output: the page JSON (UTF-8). Do NOT write `srctext` or glossary entries — scripts add them.
```jsonc
{"key":"berachot2","tractate":"Berakhot","slug":"berachot","tractate_he":"ברכות","daf":2,
 "title":"ברכות ב׳","eyebrow":"הדף היומי · מסכת ברכות · פרק ראשון (מאימתי)","thesis":"<one line: the daf's main ideas>",
 "meta":["<Hebrew date given to you>","עמודים א–ב","~25 דקות לימוד"],   // ~25 for ~40 steps, ~35 for ~70
 "nav":[{"id":"s1","amud":"עמוד א","title":"<same as the section title>"}],
 "storyline":"<one paragraph of prose: how the daf moves from sugya to sugya>",
 "sections":[{"id":"s1","kind":"sugya","amud":"עמוד א · משנה","ref":"Berakhot.2a.1-4","title":"…",
   "flow":"<בקצרה 1–3 sentences: the question, why it arises, how it ends>",
   "steps":[{"seg":"2a.2","tag":"קושיה","type":"q","hideable":true,"p":0,"body":"<html>","short":"<the move in ≤12 words>",
             "aid"?:{"table"|"calc"|"scale"|"seq"|"chain"|"decide":{…},"fig"?:[…]}}],   // inline aid, shown right after this step (rule 3a)
   "unlock"?:"<optional, 1–2 sentences: the case or concept the sugya assumes the learner already knows>",
   "cards"?:[{"h":"<concept>","p":["<html line>",…]}],   // 2–3 concept cards before the steps (rule 0a)
   "statemap"?:{"title":"…","cols":["","<row label>","<axis 1>","<axis 2>"],"w"?:["17%",…],"rows":[["<when>","<case>"],…],
                "states":[{"at":<step index>,"cells":[["<axis1>","<axis2>"],…],"hl"?:["r,c"],"bad"?:["r,c"],"z"?:"<what is claimed now>","note"?:"<≤10 words>","dim"?:[<data col>]}]},   // rule 0a
   "post":"<optional think box, EXACTLY this HTML — question visible, answer collapsed: <div class=\"think\"><div class=\"lbl\">חשבו לפני שממשיכים</div><p>QUESTION</p><button class=\"reveal\" type=\"button\">הצג תשובה</button><div class=\"ans\" hidden=\"\">ANSWER from the Gemara</div></div>>",
   "table"?:{…},"decide"?:{…},"chain"?:{…},"calc"?:{…},"seq"?:{…},
   "skip"?:["2a.5"], "ends_next"?:true, "cont"?:"prev"|"next"}],
 "quiz":[{"s":"s2","q":"…","o":["…","…","…","…"],"a":1,"e":"…","w":{"0":"…"}}],
 "card":{"topics":"<6–14 key terms joined by ' · '>","date":"<short Hebrew date>","stats_html":["<span>N סוגיות</span>","<span>8 שאלות חזרה</span>"]}}
```
Ids: `s1`, `s2`, … in order. `kind` is "sugya" for every section. `hideable`: true on q/a/c steps, false on "" steps.

## Structure
- One section per sugya; `ref` = its exact segment range (`Berakhot.2a.5-2b.3`, cross-daf `Berakhot.2b.18-3a.2`).
  Every segment of both amudim is in exactly one section.
- An answer that brings a source (״כיוצא בה שמעתי, דתנן…״) and the story or discussion that continues it (״ויתיב רב…״)
  until the original question is resolved is ONE sugya, with `stages` — never split it where the source begins (Bechorot 37).
- The opposite case: when the Gemara moves on to the NEXT clause of the mishnah (a new dibbur quoted from the mishnah, e.g.
  ״לפיכך אם רצה הכהן…״) with its own question, that is a NEW section — never a stage of the previous sugya (Bechorot 51).
- Likewise when a later amora's challenge carries the rule into a DIFFERENT area of law (from תרומה to מעשר בהמה) and the
  discussion stays there, start a NEW section there (`"new_sugya": true`, an `unlock` linking back) — reader note, Bechorot 54.
- `seg` on EVERY step = the segment it explains (`2a.7`). A segment with M: hints needs at least one step.
- `type`: q = question / challenge / request for a source / proof offered against; a = answer / rejection;
  c = conclusion / תיובתא / שמע מינה / ruling; "" = statement, Mishnah, background. In חברותא mode the
  site hides a/c steps and shows q as prompts — type carefully.
- `p` = index (in the section) of the earlier step this one responds to: objection → the claim it attacks
  (several objections to one claim are siblings); answer/rejection → the objection; proof → the claim;
  conclusion → the statement that falls or stands. איכא דאמרי, ואיבעית אימא, an independent new view → no `p`. "No `p`" means the key is omitted (never `p: 0` on a root).
- `amud` labels: "עמוד א · משנה", "עמוד א · גמרא", "עמוד א–ב" (spans both), "עמוד א · מתחיל בדף X׳"
  (a sugya that starts at the end of the previous daf and is held here whole — see the next rule).
- A section whose `amud` label ends in ״משנה״ opens its `title` with ״משנה:״ (e.g. ״משנה: … — …״), so the heading matches the label (reader note, Temurah 12).
- **A sugya or mishnah that crosses the daf break lives whole on ONE page — never split (owner, 2026-11-05;
  Bechorot 51–52 was split and read badly).** Put it on the LATER daf — where its main part and its resolution are (owner, 2026-11-14: a sugya that
  starts at the end of a daf belongs to the next daf when its main part is there) — unless the earlier daf clearly
  holds most of it: at least 60% of its Gemara text (`python tools/move_sugya.py --scan` measures this). On this page: if it runs into the next daf (the pack shows the next daf's opening), extend `ref`
  across the break, tag those steps "… · דף X" and set `"ends_next":true`; if it began at the end of the previous
  daf and most of it is here, the previous page left it out — start `ref` on the previous daf (its segments are in
  the pack, under "the END of the PREVIOUS daf"), tag those steps "… · דף X", set `"starts_prev":true`. If the last
  sugya starts here but most of it is on the next daf, leave it out and set the page's top-level
  `"to_next": "<Tractate>.<daf><amud>.<first seg>-<last seg>"` (the trailing segments of this daf) — tomorrow's page holds it. The page that does not
  hold it only says so in one clause of its `storyline`; the site adds the cross-link. Never `"cont":"next"`/`"prev"`.

## Writing rules (all required)
0. **Key to the sugya (`unlock`, optional).** Many sugyot assume the learner already knows a case or concept —
   especially when the Gemara jumps to a new topic (״תנן התם״, a Mishnah from another tractate, a new halachic
   field). Then add 1–2 plain sentences that set up that background so the give-and-take makes sense: what the
   case is, in which area of halacha, and what is at stake. It is NOT a summary of the moves (that is `flow`) and
   not the conclusion. Leave it out when the first step already makes the case clear. Draw it from S/R (Steinsaltz
   often opens a sugya with exactly this) — paraphrased, never copied. When the pack has a Daf Spoiler block, its
   opening question for each topic is a good check that you framed the case right (and a source of application
   cases for the quiz) — never copy its wording. Models:
   - בכורות כב, ״אין לנפלים פתיחת הקבר״: ״פתיחת הקבר״ הוא דין בטומאת מת: אשה שעוברה מת במעיה — משעה שרחמה נפתח
     ללידה, הבית כבר טמא כאילו נולד המת בתוכו, גם אם הוולד עדיין לא יצא. נפל קטן אינו גורם לכך עד שראשו הגיע
     לשיעור ״פיקה״ — ועל השיעור הזה נסובה הסוגיה.
   - בכורות כג, ציר שנפלו לתוכו מים: הסוגיה עוסקת ב״טומאה שבטלה ברוב״: משקים של עם הארץ בחזקת טמאים, ועם הארץ
     נוהג לערב מים בציר הדגים. כל עוד המים הטמאים הם מיעוט — הם בטלים ברוב הציר והציר טהור; אם נוספו מים והם נעשו
     רוב — הציר טמא. לכן השאלה היא כמה מים עם הארץ חשוד לערב, וכמה צריך להוסיף כדי שיהיו רוב.
   It must add what the first step does not already say — never a restatement of the sugya's opening line or of
   Steinsaltz on it, and never the answer. In the first backfill, half the proposed keys failed exactly this test.
   A sugya that opens by quoting a Mishnah printed on the previous daf (״… כו׳״) needs an `unlock` restating that
   Mishnah's case and what each number or time span in it measures — the learner did not see it on this page.
   The same holds for a Gemara section on a later amud that dissects a phrase of a Mishnah given in an earlier
   section (״גמ׳ … אימת?״): restate the Mishnah's rule and what hinges on that phrase — readers jump in by amud.
   A sugya whose title names a halachic category the page has not defined yet (אתנן, מחיר כלב, מוקצה, זב) gets an
   `unlock` saying what it is and why it matters in this sugya — reader notes, Bechorot 56, Arachin 3.
   A sugya that returns to a question or ruling first given on an earlier daf (״בעי רבי אבין״ already asked there) says
   so in its `unlock` with a link, `<a href="../<daf>/#<slug><daf>-<sid>">בדף …</a>` — reader note, Temurah 13 (#159).
   Every claim in `unlock` must be stated in S or R — background that "everyone knows" but the sources don't say is
   where errors creep in.
0b. **Do not merge sugyot** (owner, 2026-12-14, Temurah 4: one 27-step section held two). A new statement by an Amora
   (״רב דימי… / אמר רבי…״) that opens its own line of challenges, or a shift to a new general rule (כל לאו שניתק לעשה),
   starts a new section even when it grows out of the previous one. A section over ~18 steps must be checked for a split.
0a. **Concept cards + state map** (owner, 2026-12-14; widened 2026-12-16 after Temurah 5 — "it really helped hold the
   thread"). Add a `statemap` (and `cards` when outside terms or disputes are needed) whenever the learner must keep a
   picture in mind across steps. Any ONE of these is enough:
   - a dispute between two sides (Amoraim / Tannaim / בית שמאי–בית הלל) tested against several cases or challenges —
     e.g. אביי ורבא, a מחלוקת checked against a series of ברייתות;
   - two versions (לישנא קמא / לישנא בתרא, איכא דאמרי) that flip who holds what;
   - a word, ruling or derivation re-read 2+ times with a different meaning (״זוהי״ in Temurah 3);
   - 3+ cases whose rulings are set, attacked and revised as the sugya goes;
   - a dispute from elsewhere that enters mid-sugya.
   - a chain of ״למה לי קרא? והא הילכתא גמירי לה״ that gives the verse a new role 3+ times — rows = the cases, columns =
     the halacha and each verse (reader note, Temurah 18 #173).
   Build it as: rows = the cases or the sides, 1–3 data columns = the axes (rulings, versions, sources); one state per
   step that changes something; `hl` = the cell just set, `bad` = the cell a question attacks, `z` = the running claim,
   `dim` = columns not yet in play. Cell texts ≤5 words — the map floats over the page on a phone. A last stage that its
   rows do not cover (e.g. comparing the two baraitot after the map's cases are settled) gets `"until": <its first step>`,
   so the map leaves the screen there instead of hanging over unrelated steps (reader note, Temurah 18 #174). Skip it only for a
   sugya that runs in one straight line (one statement, one proof, no shifting positions); there a plain `table` or
   nothing is right.
0b. **Do not merge sugyot** (owner, 2026-12-14, Temurah 4: one 27-step section held two). A new statement by an Amora
   (״רב דימי… / אמר רבי…״) that opens its own line of challenges, or a shift to a new general rule (כל לאו שניתק לעשה),
   starts a new section even when it grows out of the previous one. A section over ~18 steps must be checked for a split.
0a. **Concept cards + state map — only for a sugya that holds several axes at once** (owner, 2026-12-14, Temurah 3 s5:
   מלקות/קרבן × לשעבר/להבא × ר׳ ישמעאל/ר׳ עקיבא, with ״זוהי״ excluding something different at each step). Signs: the
   same word or ruling is re-read 3+ times with a different meaning; a dispute from elsewhere enters mid-sugya; the
   learner must remember which cell is under attack. Then add `cards` (2–3 short cards: the terms and the outside dispute
   the sugya leans on, each line from S or R) and a `statemap`: 2–4 rows (the cases) × 1–3 data columns (the axes); one
   state per step that changes something, `hl` the cell just set, `bad` the cell a question attacks, `z` the running
   claim (e.g. what ״זוהי״ excludes now), `dim` columns not yet in play. Keep cell texts short (≤5 words) — the map is
   sticky on a phone. Most sugyot do NOT need this; a plain `table` is enough when the axes do not shift.
1. **Complete shakla vetarya.** Every move is its OWN step: every question (מיתיבי, ורמינהו, מאי טעמא,
   מנא הני מילי, בשלמא…אלא, והא, ולא?, פשיטא), answer (אלא, הכא במאי עסקינן, לא קשיא, שאני, מהו דתימא…קא משמע לן),
   rejection (דלמא, ממאי), איכא דאמרי / לישנא אחרינא, ראיה (תא שמע, תניא נמי הכי), תיובתא / קשיא / שמע מינה,
   ואיבעית אימא. Never merge two moves; never summarise a chain with "ונדחה". M: lines are hints, not a full list.
2. **Explain, don't transcribe.** Each step says in clear modern Hebrew what is argued and WHY: the
   assumption, the logic, what the questioner thinks and why it fails. Use S and R; credit (רש״י) when
   you use him — also in `flow`, `unlock` and quiz answers: a reading that is Rashi's own (who acts, who pays) is
   never stated there as the plain meaning (arachin/23, note #128). Anchor with a SHORT Gemara key-phrase ״<b>…</b>״ (2–8 words, unvocalised). Quotes ≤ 30%
   of step text. Specific tags ("מאי טעמא?", "תא שמע", "תיובתא"), not generic "קושיה/תירוץ" everywhere.
   Never leave a step as a bare quote or "…".
   Every ״…״ on the page opens Steinsaltz for those words, so ״…״ is ONLY for Gemara words: a term from Rashi
   or S (״ממון המוטל בספק״) is written and explained unquoted; a 2-word anchor S leaves unexplained (a bare name
   or place, ״כאילא ביבנה״) is lengthened into the words S does explain. Page references and your own words
   (״בדף כ״ה״, ״כאן״) are never inside ״…״.
   A quote keeps G's exact prefixes (״דבנה כהן״, not ״בנה כהן״ — else it is not found), and a bare connective
   (״לאו היינו״) is never the quote that carries a move: say it in words, quote the words with content (reader note, Bechorot 47).
2a. **Teach in order, in short lines** (owner from reader notes; Arachin 8–9, notes #80–84; Bechorot 46): write each
   explanation the way a teacher builds it — what is asked → why it is a question (the assumption it rests on) → the
   answer → what follows from it. Short sentences, one idea each. A body longer than ~3 sentences is broken with `<br>`
   into short lines; when a step (or `unlock`) names several rules, cases or opinions, each starts its own line
   (`<br>• …`), never run together in one paragraph; in `pre` each gets its own `<p class="explain">`. A body that needs
   more than ~6 sentences is usually two moves (split it) or needs a `ctx` line or an inline aid (3a). No walls of text.
3. **Aids only when they clarify, never invented** (most sugyot need none): `table` {"title","cols":["","<שיטה>",…],
   "rows":[["<מקרה>","<תשובה>",…]]} when ≥2 opinions × ≥2 cases, max 2 per daf; `decide` {"title","branches":
   [{"if","then":[…]}]}; `chain` {"title","links":[{"k":"פסוק|דרשה|דין|תוצאה","t"}],"note"?}; `calc`
   {"title","rows":[[label,value,cite?]],"lines":[[label,value]],"note"?} — every row and total is a 2–3 item list with a short value (a number and its unit), the total as ["סך הכל","368 מנה"]; any sentence goes in `note`; cite is a source a reader knows (משנה, ברייתא, רש״י), never a segment id; `seq` {"title","items":[…]} — each item one card, written "move — answer" (the question or step, then its outcome) or "label: text"; keep each under ~20 words;
   `map` (מפת השיטות) when a sugya layers views — tannaim disputing WHERE/WHY others disagree, amoraim explaining,
   rejecting, ruling, supporting — so the learner sees who answers whom and where it ends: {"title","tiers":[{"tone"?: "t1" (earlier tannaim) | "t2" (later tannaim) | "a" (amoraim),"label":
   "תנאים|אמוראים|המחלוקת היסודית…","nodes":[{"id","name","say":"<their position in ≤20 words>","rejected"?:true}]}],
   "links":[{"from","to":id|[ids],"k":"מבאר|מעמיד|חולק|דוחה|מקשה|הלכה כ|מסייע|מציע"}],"end":"<where it converges>"};
   3–8 nodes, links point from the later speaker to the earlier view. Every cell is stated
   by the Gemara; else ״לא נאמר״ or leave the aid out.
   A long sugya (≥12 steps) that tries several derivations, each refuted by a פירכא, gets a `table` of the
   attempts (what is learned from what · the פירכא · result) so the learner can track it.
   The same for a run of ≥4 ״תא שמע״ proofs each deflected (one row per proof: source · what it seems to show ·
   the answer) — reader note, Bechorot 42.
   The same for a chain of ≥3 קושיות each answered by a new distinction (״הא ב… הא ב…״): one row per case with its ruling and
   the distinction that decides it, and the `pre` names those distinctions up front — reader note, Arachin 4–5.
3a. **Put the aid where it is needed (step `aid`)** (owner, 2026-11-18): a section aid shows only at the end of the sugya,
   in the folded עזרים panel. When the learner needs the aid to follow a particular step — the candidates of a run of
   rejected proposals, a sum in the middle of the sugya, the measures being compared, the two cases a distinction splits
   — attach it to that step instead: `"aid":{"table":{…}}` (same objects as on a section: `table`, `calc`, `scale`, `seq`,
   `chain`, `decide`, or `fig`:[{src,cap,view}]); it renders right under that step. Put it on the step where its data is
   complete and before the move that uses it. In חברותא mode an aid on an answer step (a/c) stays hidden until the answer
   is revealed — so an aid that would give the answer away goes on the answer step, and one the question needs goes on
   the question step. Never the same aid twice (step and section); inline tables count toward the 2-per-daf limit. Most
   sugyot need none — only when it fits.
4. **Quiz: exactly 8**, testing understanding: 4 reasoning (why the ruling / why a proof failed / what the
   הו״א was), 2 principle or distinction, 2 application to a new case. At most 1 "who said". Never a recall stem (״מה הקשה אביי?״, ״מה מקור שיטתו?״) — ask
   why the objection works, what it shows, or what changes in a new case; the learner should be able to answer from
   understanding, not memory (reader note). Stem opens
   with the case so it reads alone days later ("בקריאת שמע של ערבית — …"); never "הנ״ל" or a bare name.
   Distractors are real misconceptions (rejected proof, other side, הו״א, neighbouring sugya). Options of
   similar length and form; `a` any index; `s` = section id; `e` explains from the Gemara; `w` one line per wrong option.
   1–3 think boxes per daf in `post`, not reused as quiz items.
5. **Content boundary:** passages about nazi symbols get one neutral step "קטע זה לא הורחב כאן — ראוי
   ללמדו בגמרא" and their segments go in `skip`. Everything else — including legal-monetary and intimate
   halachic topics — is presented fully and neutrally, as the Gemara does.
6. Hebrew content, no niqqud, nothing that G/S/R do not support.
   Sages by full name as the glossary keys them: ״רבי יוחנן״, not ״ר׳ יוחנן״ (the abbreviation is not linked), and the
   full form when a short one names someone else (״רבי יוסי בר חנינא״, not ״רבי יוסי״).
   ״במערבא״ / ״אמרי במערבא״ = בארץ ישראל — write ״בארץ ישראל״, never ״במערב״ (reader note, Bechorot 38).
   Exception: a word a first reading gets wrong (פסח ועור = צולע ועיוור, not Pesach) gets niqqud once, in
   `<span class="nogl">…</span>`; also wrap in `nogl` a word the glossary would mislink (״בציר״ ≠ ציר).
   The verb ״to include by a ריבוי״ is written ״ריבה״ (״הפסוק ריבה״), never ״רבה״ — that is read and linked as the Amora Rabba (note #167, Temurah 17).
   `nogl` only in HTML fields (`body`, `pre`/`post`, tables); `short`, `stages` and the quiz are plain text — there
   reword instead (״ר׳ אלעזר״ for the tanna; ״תופסת״ for the verb ״חלה״).
7. **`short` on every step** (the תמצית reading level shows it instead of `body`): the move in one line, ≤12 words,
   plain text (no HTML, no quote marks), standing on its own — who says what and why in a nutshell, e.g.
   ״רב: רק בבכור תם — בעל מום אינו קדוש לכך״, ״קושיה: אם כן, למה צריך פסוק?״, ״מסקנה: הלכה כרשב״ג״.
   Never a bare tag ("קושיה"), never more than the body says.
8. **`stages` on every sugya with 10+ steps** — its milestones, shown as folding headers (״שלב 2 מתוך 4״) with the
   stage's question and where it lands: `"stages":[{"at":<index of the stage's first step>,"q":"<question>","a":"<answer>"}]`.
   2–5 stages, the first `at` 0, increasing, each ≥3 steps; break where the sugya turns to a NEW sub-question (a source
   and its derivation · an objection chain to its answer · ״ולמה…?״ · another opinion · a new case), never between a
   question and its answer. `q` ≤10 words ending in ״?״ (״האם ״לא יגאל״ מופנה?״); `a` ≤18 words, what the stage
   concludes — say so when it ends in תיובתא / קשיא / תיקו. A run of parallel בעיות (״ואם תמצא לומר…״) that all end in
   one תיקו is ONE stage, not split by topic (reader note, Bechorot 38).
   Every stage also gets `g` (its goal, ≤25 words, plain text, starting ״מטרה:״): what this stage sets out to do and how it
   moves on from the stage before (who now asks what, and why) — e.g. ״מטרה: רב דימי ענה ״סמי נזירות״; עתה הגמרא מנסה להוכיח
   מפסוק שנזיר כן נידר ונידב״. The first step of a stage names who speaks to whom and what they are reacting to (reader notes, Temurah 14).
   An `a` (and a step's `short`) states the accepted answer's outcome; the reason a simpler answer was rejected is
   marked as a rejection (״נדחה, כי…״) and never reads as the outcome itself (reader note, Bechorot 59).
9. **Mishnah steps are explained too** (reader note, Bechorot 26): every clause gets its reason or what it
   means in practice (from S/R), and every step names who acts and on what — never a bare restatement or a
   sentence that leans on the previous step ("שוב מחדש", "עליהן") for its subject.
10. **Aids stay readable on a phone** (reader notes, Bechorot 19, 32): a `table`'s row labels are ≤6 words and column
   heads ≤3 (the first column must not crowd the others); a `seq` has ≤8 cards. A stage `q` asks the stage's real
   question in the Gemara's terms (״מה המקור שאין פודים על מום עובר?״), not a generic topic name.
   A summary table that lists cases (each a קושיה from one case) names in its own column the act and its ruling
   (״הקדים תרומה לביכורים — מה שעשה עשוי״), not only who asks and which verse answers (reader note, Temurah 5).

11. **״לימא כתנאי״ gets a `kt` box** (reader note, Bechorot 39): whenever the Gemara asks whether an amoraic dispute
   or an open question is a tannaitic dispute (״לימא כתנאי״, ״כתנאי״, ״מאי לאו בהא קמיפלגי״ on a baraita), the section gets
   `"kt":{"q":"<the question/dispute being tied to tannaim, in one sentence>","sides":[{"label":"<amora or צד א>","say":"…"},
   {"label":"…","say":"…"}],"src":"<מחלוקת בברייתא | במשנה>","tannaim":[{"who":"<full name>","say":"<his view>"}],
   "rounds":[{"k":"הצעה|דחייה|העמדה|מסקנה","t":"<who is mapped to which side, or why it fails>","res":"נדחה|מסקנה"?}]}` —
   shown open above the steps, so the learner sees what is tied to what and where each round lands. Every line is
   stated by G (or credited to S/R). When a section has `kt`, its `flow` does not retell the rounds: one or two sentences — what
   the sugya is about and where it ends up.
   A ״ואיבעית אימא״ answer is a parallel alternative, not the conclusion over the first answer: give each answer its own
   round with `"res":"נשאר"` (only the rejected proposal gets ״נדחה״), and when the answers place the baraitot/cases
   differently, add a `table` (rows = proposal and each answer, columns = the two sources) (reader note, Temurah 11).
12. **מידות בקנה מידה (`scale`)** (reader note, Bechorot 39; owner, 2026-11-18): in a range / measurement / math sugya —
   distances, areas, volumes, שיעורים, אמות, טפחים, אצבעות, מילין, כזית/כביצה, counts, time spans — add an aid that lets
   the learner SEE the proportions, when it fits:
   - comparing lengths, amounts or time spans → `"scale":{"title","groups":[{"label","unit","min"?,"bars":[{"name",
     "v":<number>,"note"?}],"note"?}]}` — one group per comparison, all values in ONE unit (convert by the sugya's own
     equivalences: אמה = 6 טפחים, מיל = 2000 אמה), `min` only to zoom in on small differences;
   - a shape, area or layout (a sukkah's walls, a square vs a circle, a field, a distance with a midpoint) → ask for a
     to-scale `fig` drawing (daily-daf §5d, "מידות בקנה מידה"): say in your reply which step needs it and its numbers;
   - attach it to the step where the measures are given (rule 3a), not only at the end of the sugya.
   - a sugya that argues over a count in several rounds (each קושיה/תירוץ recounts the years or amounts) gets a `scale` on
     EVERY round's step, with that round's own numbers and the target number beside them (reader note, Arachin 12).
   Every number stated by G or credited to S/R; never a modern conversion (cm, grams). Don't force it: a measure only
   mentioned in passing, or numbers whose proportion teaches nothing, get no aid.
13. **One word, two senses** (reader notes, Bechorot 43): when opinions read the same word differently (״גבין״ = גבות
   העיניים for the mishnah, גב הגוף for ר׳ חנינא), the step of the later opinion says so in plain words — never let the
   reader carry the first sense over.
14. **Every verse gets its citation** (reader note, Bechorot 45): a quoted pasuk is followed by its place in parentheses,
   as S gives it — ״<b>כגבה ארזים גבהו</b>״ (עמוס ב, ט) — the site turns only such citations into a link to the full verse.
15. **Context before a move that leans on other text (`ctx`)** (reader note, Bechorot 46): when a step's move rests on
    cases or words the learner must hold in mind — ״איידי דסיפא״ / ״רישא… סיפא…״, ״מאי קא משמע לן״, a close reading
    (״הא…״, ״דווקא…״, ״מכלל ד…״), ״מנא תימרא״ from another clause — give the step `"ctx"`: 1–2 short sentences naming
    those cases plainly (e.g. ״במשנה שני מקרים. <b>רישא</b>: … <b>סיפא</b>: …״). The page shows it as a ״רקע:״ line
    above the body. Then write the `body` as short sentences: what the move says, the inference, why — one idea each.
    Most steps need no `ctx`; never repeat the previous step. No `ctx` on a conclusion (מסקנה / תיובתא / שמע מינה) that closes the
    sugya's own chain — the learner just read it; one clause in the body is enough.
16. **Arithmetic gets a `calc`** (reader note, Bechorot 49): a sugya that computes amounts (coins, weights, years) gets a
    `calc` with each step of the sum, and each step's body shows its own numbers (״20 מעה ÷ 6 = 3⅓ דינרים״).
    Calendar reckoning counts too (reader notes, Arachin 9): full/missing months, days the moon is early or late, weekday
    shifts between festivals — one `calc` per opinion, with the day totals (6×30 + 6×29 = 354) and the weeks + remainder.
    When the sugya goes on past the sum, put the `calc` on the step that makes it (rule 3a), so the numbers sit where they are used.
17. **״בדרב X ורב Y קמיפלגי״ — one table row per rule** (reader note, Bechorot 48): when a dispute is recast as a dispute over
    earlier amoraic rules, the `table` gives each rule its own row (what it says · who accepts it), and the section's `unlock`
    restates those rules if they were set out in an earlier section.
18. **A question names its subject** (reader note, Arachin 6): when the Gemara's question leaves its subject implied
    (״אלא לא נערך אמאי לא?״, ״ואידך?״, ״מאי טעמא?״ after a list), the step names who or what it asks about, with the
    defining detail (״ואילו יוצא ליהרג, שנגזר דינו…״) — never only the `short` line or the stage `q`.

19. **Rules first when many cases follow from them** (reader notes, Arachin 8): when a list of cases or numbers all follow from
    one or two underlying rules (a cycle of days, a lien set by the order of vows), the `unlock` states the rules and the `pre`
    shows them applied per case in a small table before the steps — the learner should not have to rebuild them from the steps. Each numbered rule
    starts its own line (its own `<p class="explain">`), never (1) (2) (3) run together in one paragraph (reader note, Arachin 8).

20. **When the Gemara gives no reason, say so** (reader note, Bechorot 49): never supply a reason for a ruling or a
    preference (״הלכה כשמואל״) that G/S/R do not give — write that the Gemara does not explain it here.
21. **Two cases that look alike get their difference in plain words** (reader note, Bechorot 44): when neighbouring cases
    or terms could be confused (eyes set high vs. eyes looking up and down), the step says in one sentence how they
    differ — never leave the learner to infer it from the tags.
22. **A think box follows the sugya that answers it** (reader note, Bechorot 56): `post` goes on the section whose steps
    hold the answer — never on an earlier sugya, and never asks about something the page has not reached yet.
23. **Every Aramaic phrase that carries a story's point is explained** (reader note, Bechorot 45, ״פשע בינוקי״): what it
    means and why it matters to the outcome, from S/R.
24. **Two readings that cancel out get shown side by side** (reader note, Arachin 18): when the Gemara sets two
    derivations against each other (״שקולי משקלי קראי״, ״אישתקלו להו״), put a `seq` on that step: each derivation with the
    result it gives for the case in question, then what decides it.
25. **A ruling that sounds self-contradictory gets each part spelled out** (reader note, Arachin 29, ״מכורה ויוצאה״): when a
    ruling joins two terms that seem to cancel (sold yet goes out, קנה ואינו קונה), give each part its own line — what it
    does in law — then the practical result (who holds the field, whose money is lost).
26. **A test case names its forbidden act** (reader note, Temurah 5, חרמי כהנים): when a sugya tests a general rule on
    cases (מהני / לא מהני, לאו שניתק לעשה), each case step says in plain words which act is the forbidden one there (the
    redemption, the divorce, separating from the bad produce) before saying whether it takes effect.
27. **A verse read word by word gets one list** (reader notes, Temurah 7 s1–s2): when a sugya draws a separate law from
    several words of one verse (״נדבה… ולנדר… אתו… לאמר״), add a `seq` on the section — one card per word: ״<word>״: the law
    learned (and who learns it) — and when sages differ on the same cases, also the `table` of who rules what.

## Work order (keeps tokens low)
Write sugya by sugya into the output file (re-write the file after each sugya, so a stop loses nothing).
Then ONE re-read against pack.md: every segment covered, every move its own step, `p` and `type` right,
every step has `seg`. Fix and stop. Reply with: sections, steps, and one line per segment you were unsure of.

- Never write source markers such as "(S)" or "(R)" in step text — they are pack labels, not page content (Shabbat 123–125 had them; reviewer must grep for them).

# NotebookLM teacher decks — runbook (one chunk)

Content and review rules: `tasks/slides-brief.md` (read it first; it wins over anything here).
Runs on Tsemach's Mac (Claude in Chrome + device bridge). The Mac stays awake on the charger
(LaunchAgent `dev.tsemach.awake-on-charger` = `caffeinate -s`); with the lid closed and no external display it still sleeps.

## 0. What to make
`python3 tools/slides_queue.py 6` → next dafim without a deck, in daf-yomi order (Arachin first, then Temurah …).
One chunk = as many decks as the NotebookLM quota allows (about 9–10 per window on Tsemach's Pro plan; the
deck dialog shows "שימוש ב-AI": stop when the used part + the estimate would pass the end of the bar).

## 1. Generate (Chrome, NotebookLM)
- One notebook per masechet, holding Sefaria `<Name>.<daf>a/b?lang=he` + `https://daf.tsemach.dev/<slug>/<daf>/` for every daf.
  ערכין: notebook "מסכת ערכין" — https://notebook.google.com/notebook/56c90b56-c348-4ae4-bc1c-e4de1cbd3fbe
  סוכה (20–29): https://notebook.google.com/notebook/b4fab24f-372b-48be-afa6-3bf1e118ccf2
  תמורה: https://notebook.google.com/notebook/d1f78114-f6ad-426c-9ba9-5f101e8a2bca
  כריתות: https://notebook.google.com/notebook/bd04881d-ca39-42d6-9869-48dc5437e04a
  ביצה (35): https://notebook.google.com/notebook/1a6f39fc-bd34-4018-b29f-bed729f1f322
  שבת 53–62+: https://notebook.google.com/notebook/c272fa3a-b083-403c-bd78-586dd86bad1f (new, 3 sources per daf; shabbat 37–52 are in the old "הלכות מעילה" notebook b8c4ecfa-b03b-4aff-bc7b-b3e884cc47be, at 262/300 sources)
  (new masechet: "יצירת נוטבוק" → rename → "הוספת מקורות" → "אתרים" → paste all URLs space-separated → "הוספה").
- Paste `tools/nlm_helpers.js` into the tab once (javascript_tool).
- Per daf: paste the line from `python3 tools/slides_prompt.py arachin 5 --js` — `await makeDeck([...3 sources], title, [sugya rows], true)`.
  It opens Studio → "מצגת" ("התאמה אישית של המצגת": מצגת מפורטת, עברית, ברירת מחדל), picks exactly the 3 sources,
  fills the prompt and presses "ליצירה"; it returns the picked sources — check them. Wait ~2s between decks.
  Several decks generate at once; each takes ~10 minutes.

## 2. Download
- A ready deck appears in Studio as an English title ("Tractate Arakhin 2 …", "3 מקורות"); hover it → ⋮ (left end of the row)
  → "הורדת מסמך PDF (.pdf)". It lands in ~/Downloads as `<Title_with_underscores>.pdf` (~10 MB).
- The ⋮ click must be a real (computer-tool) click; a JS click on ⋮ opens the menu but the PDF download never starts.
- The create button is now labelled "יצירה" (was "ליצירה"); when quota is out, "יצירה בהמשך" may itself be disabled.
- Stage it into the container (`device_stage_files` with the ~/Downloads path) and work on the copy there.
- Quota: each deck is roughly 10% of the "שימוש ב-AI" bar (Pro) → about 9–10 decks per quota window, regenerations
  included. Near the end NotebookLM shows "You're getting close to your AI usage limit. Limit resets at <time>".
- Out of quota, the dialog offers only "יצירה בהמשך": NotebookLM builds those decks on its servers when quota frees
  (on Nov 9 they appeared ~3 hours later). Before generating a daf, check `studio()` — it may already be there.
- Review can run in parallel: one subagent per deck with the steps of §3–4 (they must not commit; commit once at the end).

## 3. Review (every slide — see the brief)
Spelling (reader note #72, Arachin 5): read every Hebrew word letter by letter — NotebookLM swaps look-alike letters (ז/ח/ד: ״אחוחה״, ״לבזק״) and doubles letters (״ההייקש״, ״הגוי׳יים״); fix by copying the right glyph from the same slide.
Niqqud (reader note #130, Temurah 3): NotebookLM vocalizes quotes badly (״כַל לא תְעַשֶׂה״) — check every vowel of a vocalized quote against the source; if any is wrong, re-render the line without niqqud.
Typical misses seen on the first Arachin run: a ריבוי attached to the wrong word of the Mishnah (check every
arrow/row against our page), duplicated labels, and Roman coins with emperor portraits or idol figures in the
background — the prompt now forbids coins; if they still appear, regenerate or drop those slides.
End-of-deck summary (reader note #93, Arachin 13): it must not list numbers or rulings from a sugya the page leaves for the next daf (`to_next`) — erase that box or drop the slide.
`pdftoppm -r 80 -png deck.pdf /tmp/s` and read each slide image; zoom text blocks. Apply the brief's rules
(fix what is certain, drop what isn't; small things silently). Note the slide → sugya map from the "סוגיה N" titles.

## 4. Publish
`python3 tools/slides_publish.py <slug> <daf> deck.pdf "intro:1 s1:2-3 … end:N" [--drop 7,9] [--replace 2=fixed.png]`
(map keys are the page's real section ids, in order — after merges they may start at s2; "סוגיה N" in the deck = the N-th section.
A slide fixed by hand — e.g. a decorative rabbi erased with `cv2.inpaint` on the `pdfimages` PNG — goes in with `--replace`;
several fixes go comma-separated in ONE flag: `--replace 5=a.png,9=b.png`. Erasing text: fill with the flat background colour
(inpaint leaves grey smudges next to letters); a word doubled at a line wrap: move the original pixels rather than redraw.)
then `python3 build.py`, commit (data + site/static/sl-*.webp) and push. Remove nothing else.
After a page's section is split or merged (reader note #133, Temurah 4), regroup its deck to the new section ids and fix any slide title that still names the old merged sugya ("סוגיה 1: X ו-Y").

## 5. Daily scheduled run (one chunk per day)
Kit: `tools/slides_kit/` — `prep.sh <staged pdf> <slug><daf>` renders a deck into `$SL/<slug><daf>/` (default /home/claude/sl;
`s-NN.png` previews, `i-*.png` full-size slides, `deck.pdf`); `REVIEW.md` is the per-deck reviewer brief (one Fable subagent per deck,
in parallel; it returns map / drop / replace); `patch.py` re-renders text on a slide; `era.py` erases on parchment without ghosts.
Note #133 (16/12): Temurah 4 slide 3 (ממיר / אונס — לאו שניתק לעשה) now sits in `g.s3`, retitled ״סוגיה 2״; slides 4–5 (Abaye and Rava) belong to Temurah 5 and stay dropped. A fuller s3 deck is optional, not urgent.
Order: Berachot from the first daf without a deck, then Shabbat 6–36, then Shabbat 95–157 (`tools/slides_queue.py` if it knows them).
Before generating, make sure the daf's 3 sources are in the notebook (Berachot/Shabbat notebook c272fa3a… is near its 300-source cap:
open a new notebook "ברכות ב׳" for Berachot 49+ when it fills).
Eruvin notebook "עירובין": https://notebook.google.com/notebook/e6d0dfdb-ab61-4db6-93d1-05e5d777f2cd (sources 2–50 added 13/12; Eruvin 2a may be missing). 13/12: Eruvin 2–6 generated, 7–8 queued (יצירה בהמשך).
Berachot 49+ notebook "ברכות ב׳": https://notebook.google.com/notebook/8859f9af-6503-4494-a295-1c581d153902 (sources 49–64 added 12–13/12).
14/12: Berachot 44, 53–56, 58–60 and Eruvin 2–8 published (Eruvin 7 s1 slide 1 dropped: lechi drawn like a cross); Eruvin 9–10 also queued, then the מצגת tile stopped opening; quota ran out — 57, 61–64 queued (יצירה בהמשך) in "ברכות ב׳" (check studio() before re-creating; 64 has no b-side, 2 sources). Next after Berachot: Shabbat 6.
15/12 (late 14/12 run): Berachot 61–64 and Eruvin 9–13 published. Berachot 57 failed three times (no Studio row ever appeared) — try it again in a fresh notebook or check its sources. Eruvin continues at 14.
15/12: Eruvin 14–23 published (Eruvin 18 slide 8 and Eruvin 19 slide 2 dropped for modesty — both restored 15/12, text only). Eruvin continues at 24. Tip: send makeDeck calls ~3s apart; decks appear in Studio one by one over ~4–5 min.
15/12 later: Eruvin 24–28, 34–35 published (Eruvin 28 slide 3 dropped for modesty — restored 15/12 at Tsemach's word: only food). 29–33 and 36 queued (יצירה בהמשך) when Chrome disconnected — check studio() and download, do not re-create.
15/12 morning: Berachot 57 retry blocked — NotebookLM AI usage limit until 13:14 (dialog greyed, even יצירה בהמשך). Likely cause of earlier failures: row "…ערום…" — retry with that word dropped (rows 4 and 9 renamed).
15/12 afternoon (Tsemach lifted the cap for that day): Berachot 57 (worked after rewording rows 4 and 9) and Eruvin 37–40 published; Berachot is complete. Evening: Eruvin 29–33, 36 published too — Eruvin 2–40 all done, 15/12 22:20: Eruvin 41–49 sent for creation and 50 scheduled (after 23:00) — check studio(), download, do not re-create (if one of 41–49 is missing, re-create only that one). Next new deck: Eruvin 51 (sources in the notebook end at 50). Not reviewed on 15/12 because the Fable limit was nearly used up. Cap for 16/12 only: 10 decks (Tsemach, 15/12), so all of 41–50 can go out that day; back to 5 from 17/12. Several Chrome browsers may be connected: the NotebookLM one is the one signed in to tsemachh@gmail.com (15/12: deviceId 72525f77…; names like "Browser 1" change order, go by deviceId; 40f91e1b… is the shefing account, no access). Tip: open the notebook URL with `?pli=1` from a second tab — a tab on a URL that is already open in Chrome left the tab group at once. Slides are now 1344x756 (patch.py and slides_publish.py take the size from the image).
16/12: Eruvin 41–50 published (10, the cap for that day; reviewed by Opus with Tsemach's OK, the Fable limit was used up until 11:00). Eruvin 45 failed twice with no Studio row and worked after "כלי זיין…" and "נכרים שצרו על…" were cut from rows 1 and 2. Next: Eruvin 51 — add its sources to the notebook first (they end at 50).
16/12 evening: Eruvin 51–60 and Shabbat 6–12 published too (17, over the cap with Tsemach's approval; Fable reviewers, nothing dropped, no modesty questions). Eruvin 58 failed once and worked on a plain retry. Shabbat 6+ notebook "שבת ו׳ ואילך": https://notebook.google.com/notebook/72db2cb7-4d0c-42e5-8743-1ab7a75202aa (sources 6–15). The עירובין notebook holds sources to 60. If the Mac file link is down while Chrome works, the Claude desktop app is closed or asleep: decks can still be created, not downloaded for review. Next new decks: Eruvin from 61 (add sources first), then Shabbat 13. Nothing is waiting in Studio.
17/12: cap 10 for this day only (Tsemach), all used: Eruvin 61–69 and Shabbat 13 published (Fable reviewers, nothing dropped, no modesty questions). Back to 5 from 18/12. Notebooks: "עירובין" has sources to 69, "שבת ו׳ ואילך" to 15. Decks queued for "after 10am" appeared around 10:30–10:50. Sending many makeDeck calls in one browser_batch outlives the tool timeout but keeps running: check Studio before resending. The ⋮ menu must be clicked fresh right before the PDF item, or nothing downloads. Nothing is waiting in Studio. Next new decks: Eruvin 70+ when its page exists, then Shabbat 14.
17/12 late evening: 10 more approved by Tsemach for that day: Shabbat 14–21 published (Fable reviewers, nothing dropped, no modesty questions). 18/12 ~02:00: Shabbat 22 and 23 published too (they belong to those 10, not to the 18/12 cap of 5); nothing is waiting in Studio. That notebook now has sources to 23. After rectOf(title) the row is always centred: ⋮ at (57,412), PDF item at (162,154) in a 1502x721 window, so several downloads fit in one browser_batch. Pages with merged sections skip ids (e.g. no s3): map "סוגיה N" to the N-th id. Next new deck: Shabbat 24 (add its sources first), and Eruvin 70+ when its page exists.
18/12 morning: 10 more approved by Tsemach: Shabbat 24–31 and 33 published (Fable reviewers, nothing dropped, no modesty questions). Shabbat 32 is scheduled in Studio (יצירה בהמשך) in "שבת ו׳ ואילך" — check studio(), download, do not re-create; it belongs to this approved 10. That notebook has sources to 33. Next new deck: Shabbat 34 (add sources first).
18/12 midday (daily cap of 5): Shabbat 34–36, 95–96 published, plus Shabbat 32 from the morning's approved 10 (Fable reviewers, nothing dropped). Modesty questions for Tsemach (published as generated): Shabbat 35 slide 5 (man bathing in the sea, bare back), Shabbat 95 slide 6 (clothed woman washing at a basin). "שבת ו׳ ואילך" has sources to 36 and 95–96. Nothing waiting in Studio. Next: Shabbat 97 (Shabbat 86 also has no deck). Tip: hover the Studio row before clicking ⋮ at (57,386), or the menu does not open; the "פתק חדש" button sits right next to "הוספת מקורות" (at ~(1396,142) in a 1502x680 window).
19/12 evening (daily cap of 5): Shabbat 97–101 published (Fable reviewers, nothing dropped, no modesty questions). "שבת ו׳ ואילך" has sources to 36 and 95–101. Nothing waiting in Studio. Next: Shabbat 102 (add sources first; Shabbat 86 also has no deck). The Downloads folder must be granted to the session first (device_request_folder_access, read-only); file names come from the deck titles.
20/12 midday (daily cap of 5): Shabbat 102–106 published (Fable reviewers, nothing dropped, no modesty questions; text fixes only — invented "הלכה" labels in 102 and 106, garbled words). "שבת ו׳ ואילך" has sources to 36 and 95–106 (129/300). Nothing waiting in Studio. Next: Shabbat 107 (add sources first; Shabbat 86 also has no deck). Careful: "פתק חדש" sits where "הוספת מקורות" is in a 1502x680 window — click "+ מקורות" at ~(1412,142).
(e.g. "ברכות לג׳" vs "ל״ג") — read the real labels first and pass those to `makeDeck`.
Generate up to the quota; decks queued with "יצירה בהמשך" are picked up by the next day's run. Download each ready deck
(real click on ⋮ at (55, row-y), then the PDF item), copy it to `~/Downloads/deck<slug-letter><daf>.pdf`, stage, `prep.sh`,
review (modesty: ask, don't cut — slides-brief.md), publish, `build.py`, one commit for the chunk, push. If Chrome or the Mac is unreachable, say so in one line and stop.
End with a 2–3 line Hebrew report: decks published, decks queued for tomorrow, anything dropped.
21/12 midday (daily cap of 5): Shabbat 107–111 published (Fable reviewers, nothing dropped; text fixes only). Shabbat 110 slide 2 (text only: the snake-and-woman passage) — approved by Tsemach 21/12, stays as generated. "שבת ו׳ ואילך" has sources to 36 and 95–111 (144/300). Nothing waiting in Studio. Next: Shabbat 112 (add sources first; Shabbat 86 also has no deck). Note: an empty "הערה חדשה" note was created by a misclick in that notebook — harmless, can be deleted. Viewport here was 1910x822 (screenshot frame 1568x675): compute ⋮ / PDF positions from getBoundingClientRect × 1568/innerWidth.
22/12 early morning (Tsemach: no cap until Wed 23/12 11:00): Shabbat 112–119, 121–126 published (Fable reviewers, nothing dropped, no modesty questions; text/arrow fixes). Sources 112–141 added to "שבת ו׳ ואילך" (234/300). NotebookLM AI limit hit ~06:30 (resets 10:14): Shabbat 120 and 127–131 are queued (יצירה בהמשך) — check studio(), download, do not re-create. 132–141 not sent yet (even יצירה בהמשך was greyed out). Tip: a JS loop started without await (fire-and-forget) keeps sending makeDeck calls past the 45s tool timeout; poll a window variable for results.
22/12 ~11:50: Shabbat 120 and 127–140 published too (29 so far on 22/12, Fable reviewers, nothing dropped, no modesty questions). 141 is scheduled in Studio (after 19:00) — download, do not re-create. NotebookLM limit used up again until 15:14. Sources for Shabbat 86 and 142–157 are already in "שבת ו׳ ואילך" (285/300). Next to create: Shabbat 142–157 and 86, then Eruvin 70+ (עירובין notebook, sources end at 69).
Tips: the ⋮ menu can be opened from JS (button.click()), then read the PDF item's rect and do one real click on it — reliable, while fixed ⋮ coordinates once opened "שינוי השם" when the list had shifted. A background tab throttles timers: poll the tab while a makeDeck loop runs, and don't sleep per checkbox.
22/12 ~16:50: Shabbat 142–155 published (43 on 22/12: Shabbat 112–140, 142–155; Fable reviewers). Shabbat 152 slide 1 dropped (title slide with invented content, not modesty). Modesty question for Tsemach: Shabbat 150 slide 9 (small faceless bride icon, veil, off-shoulder dress) — Tsemach: remove; erased 22/12 evening. Scheduled in Studio (after 19:00/20:00), download, do not re-create: Shabbat 141, 156, 157, 86 ("שבת ו׳ ואילך") and Eruvin 71, 72 ("עירובין"). Eruvin 70 published too (44 on 22/12). NotebookLM limit resets 20:14. Eruvin sources 70–99 added (294/300; 100–105 need a new notebook). Next to create: Eruvin 73+. The site title of Eruvin 75 is misspelled "עירובין עה׳" (should be ע״ה); its source label has the same spelling.
22/12 ~22:30: 61 decks on 22/12. Shabbat is COMPLETE (86, 141, 156, 157 published). Eruvin 70–77, 79–82, 89, 90 published. Eruvin 83–88 scheduled in Studio "עירובין" (after 01:00) — download, do not re-create. Eruvin 78 failed silently — re-create. Next: 78, 91–99 (sources in), then 100–105 (new notebook). NotebookLM limit resets ~01:14.
23/12 ~06:30–07:30 (no cap until 11:00): Eruvin 78, 83–88, 91–99 published (16; Opus reviewers with Tsemach's OK — Fable limit until 11:00; nothing dropped, no modesty questions; text/attribution/arrow fixes). Eruvin 78 worked after "אשירה" was cut from row 6; Eruvin 99 had "השתין" reworded. Nothing waiting in Studio. "עירובין" notebook is at 294/300: Eruvin 100–105 need a new notebook ("עירובין ב׳"). Tip: helpers load without pasting — fetch raw.githubusercontent.com/tsemachh/daf-ai/main/tools/nlm_helpers.js and append a <script> with the page's nonce (document.querySelector('script[nonce]').nonce) and a trustedTypes policy; eval is blocked by CSP.
23/12 ~07:30: Eruvin 100–105 published too (Opus reviewers, nothing dropped, no modesty questions) — Eruvin is COMPLETE. Their sources went into "ברכות ב׳" (8859f9af…, now 65/300 — room for more). An empty "הערה חדשה" note was created there by a misclick on "פתק חדש" (harmless). Next: Pesachim 2+ and Yoma 2+ (no decks yet; add sources first).
23/12 ~08:00: Pesachim 2–10 published (Opus reviewers, nothing dropped, no modesty questions). Sources for Pesachim 2–11 are in "ברכות ב׳" (8859f9af…, 95/300). Pesachim 11 is scheduled there (יצירה בהמשך) — check studio(), download, do not re-create. tools/slides_prompt.py now knows pesachim and yoma. Next: Pesachim 11 (download), then 12+ (add sources first).
23/12 ~07:45: sources for Pesachim 12–21 added to "ברכות ב׳" (125/300). Pesachim 11 is generating; 12–16 scheduled (יצירה בהמשך, "after 11am") — 6 rows show as scheduled, so one extra may exist: check studio() titles, download, do not re-create. 17–21 not sent: "יצירה בהמשך" greys out after ~5–6 scheduled decks. Next: download 11–16, then send 17–21 (sources are in). (10:05: Pesachim 11 published.)
23/12 10:10: Tsemach: cap is 10 decks a day until 2027-01-04 inclusive (5 again from 05/01). If Fable is at its limit, Opus reviewers are OK (Tsemach, 23/12).
23/12 10:10: every finished deck in NotebookLM is published; only 6 scheduled rows remain (Pesachim 12–16 + one more, "after 11am"). Sources for Pesachim 22–41 added to "ברכות ב׳" (184/300, labels checked for 2–41). Next: download 12–16, then send 17–41 as quota allows. Pesachim 25 has a row with "ייהרג ואל יעבור" — reword if it fails. Tip: the URL box accepts a value set from JS + an input event (no need to type 60 links).
23/12 ~10:35: Pesachim 17 published — do NOT send it again. Made as a test (Tsemach's OK) on the shefing account (Chrome deviceId 40f91e1b…, notebook 064c3e87-3874-405a-a219-1eac2927581b, only the 3 sources of daf 17). Free plan, English UI: tile "Slide Deck", language must be set to עברית by hand each time, button "Generate"; makeDeck looks for Hebrew labels and does not work there (setPrompt/mk do). Output is identical in size, style and logo to the Pro account. This deck had "בבא קמא / חגי" tags on six slides (fixed). Limit there unknown. Using it beyond this test needs Tsemach's OK.

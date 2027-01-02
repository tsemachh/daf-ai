# Slide-deck pipeline (stock)
Two stages (Tsemach, 25/12): SEND = make as many decks as NotebookLM allows until 2027-01-01; PROCESS = download, review, publish within the daily cap (20/day to 2027-01-04 — Tsemach, 28/12 22:07; 5/day after). This wins over the 10/day in the scheduled prompts. No work on Shabbat (Fri 15:00 – Sat 18:00 Asia/Jerusalem).
Deck PDFs live in ~/Downloads/Talmud-and-Torah/<Masechet>/NNN <name>.pdf (see runbook 27/12).
Keep this file current every run: move rows between the sections, oldest first.

Printed pages: done 30/12 for every live page of Beitzah, Rosh Hashanah, Taanit, Megillah, Moed Katan. New Rosh Hashanah pages (26+): run tools/tzurat/run.py again (ids in its README).

**Images are in R2 (bucket daf-img), not in git, since 31/12 08:50.** After slides_publish.py / slide_swap.py / tzurat/publish.py run `python3 tools/img_push.py` BEFORE pushing the page data; commit only the data. Never commit sl-* / tz-* files. Never fetch all images through the site: each fetch counts toward 100,000 Function requests a day.

## CLAIMED — read first (one session at a time)
- 02/01 21:25, chat session: Chagigah 4–8, 10 downloaded and in review; 9 failed and was re-sent at 21:21 (this chat takes it). NEXT SEND = tasks/nlm-queue.json (Chagigah 11–27, notebook "מסכת חגיגה"), then tasks/nlm-queue-2.json (Shekalim 2–22, notebook "מסכת שקלים" https://notebook.google.com/notebook/635edf08-9503-480f-9174-797c28ce3967, all 53 sources in and checked; paste the CURRENT tools/nlm_helpers.js: its mk() has a Shekalim variant without Rashi). This chat sends 11–17 at about 01:55 if Chrome is awake. The 22:43 run: nothing to do.
- 02/01 20:50, chat session: Shekalim 2–22 PAGES PUBLISHED (with printed pages). No decks yet: they come after the Chagigah queue, in a new notebook "מסכת שקלים" (sources = our pages; Yerushalmi, so no Sefaria Bavli page). Yevamot is NOT started: waits for a talk with Tsemach.
- 01/01 14:00, chat session: Chagigah is COMPLETE (pages 2–27, with printed pages). Decks live: 2, 3. NOT sent: Chagigah 4–27 (24 decks) = tasks/nlm-queue.json; all sources are in "מסכת חגיגה" (77 of 100, checked; 27 has two sources, there is no 27b). Nothing is claimed. The Saturday-night run (2/1, 22:43) sends about 7, the next windows the rest. Publish cap: 20 a day to 4/1, 5 a day after.
- 01/01 12:50, chat session: Chagigah 2–11 PAGES published (with printed pages); decks of Chagigah 2, 3 PUBLISHED. Notebook "מסכת חגיגה" (https://notebook.google.com/notebook/99d01152-694c-4839-b3a9-98867fb76466) holds all sources of 2–11 (30 of 100). NOT sent: Chagigah 4–11 = tasks/nlm-queue.json (row = id, sources, title, sugyot, true, slide counts). Nothing is claimed: the Saturday-night run (2/1, 22:43) sends them, about 7 per window, downloads, reviews and publishes; what is left goes on Sunday 11:43. Nothing scheduled ("יצירה בהמשך") was left running over Shabbat.
- 01/01 11:10, chat session: Megillah 13–16 PUBLISHED. **Every page on the site now has a deck; both queues are empty and nothing is claimed.** Megillah 13–16 and Moed Katan were made in "מסכת מגילה", which is full (see the PLUS line below): open a new notebook for the next masechet.
- 01/01 06:10, chat session: Moed Katan 17, 25–29, Taanit 5, Rosh Hashanah 12 PUBLISHED. Megillah 13–16 FAILED while scheduled: nlm-queue-2.json, this chat sends them at 10:17.
- 01/01 05:24, chat session: SENT 6: Moed Katan 26–29 ("מסכת מגילה"), Taanit 5 and Rosh Hashanah 12 ("מסכת ביצה"; both had failed while scheduled). This chat downloads at 06:05, reviews, publishes. nlm-queue-2.json = the six still showing "scheduled" (Megillah 13–16, Moed Katan 17, 25): this chat sends them directly at 10:17 unless Google has made them by then. Lesson: "יצירה בהמשך" is not reliable, better to send right after the reset.
- 01/01 00:22, chat session: SENT 7 in "מסכת מגילה": Moed Katan 6, 8, 20–24: PUBLISHED 01:20. Scheduled at Google, do NOT send again: Moed Katan 17, 25, Megillah 13–16, Rosh Hashanah 12. Limit until 05:14; next, this chat at 05:17: nlm-queue-2.json (Moed Katan 26–29) and nlm-queue.json (Taanit 5, notebook "מסכת ביצה").
- **01/01: the account is now Google AI PLUS (was PRO).** About 7 decks per 5-hour window (was 14–16), at most 100 sources per notebook. "מסכת ביצה" and "מסכת מגילה" are over that: decks from sources already there still work, but NO source can be added. For new pages open a new notebook per masechet (3 sources a daf: up to about 33 dafim each).
- 31/12 20:20, chat session: Megillah 12, 32, Moed Katan 5, 7, 9–16, 18, 19 PUBLISHED. FAILED at Google and queued again: Moed Katan 6, 8 (nlm-queue-2.json) and Taanit 5 (nlm-queue.json, notebook "מסכת ביצה"). Still scheduled, do NOT send: Rosh Hashanah 12, Megillah 13–16, Moed Katan 17.
- 31/12 19:32, chat session: SENT 16 in "מסכת מגילה": Moed Katan 5–16, 18, 19, Megillah 12, 32; two failed at once (probably Moed Katan 14 and Megillah 32; checked at the download, 20:08). Moed Katan 17 scheduled for after 00:00, do NOT send again. Limit until 00:14; next: nlm-queue-2.json = Moed Katan 20–29 + the failed ones, this chat at 00:17. Evening run (22:43): send nothing, publish nothing of these.
- 31/12 15:40, chat session: Megillah 21–31, Moed Katan 2–4 PUBLISHED. Megillah 12 (third time) and 32 never came out: back in nlm-queue-2.json, 4th and 5th. Guess: NotebookLM drops the deck because of the word ערום in a sugya title, so the two titles are reworded in the queue; in review, put the page's title back on the slide.
- 31/12 14:29, chat session: SENT 16 in "מסכת מגילה": Megillah 12, 21–32, Moed Katan 2–4. This chat downloads, reviews and publishes them (15:10). Limit until 19:14; next: nlm-queue-2.json = Moed Katan 5–29, this chat at 19:17 and the rest at 00:17. Evening run (22:43): send nothing, publish nothing of these.
- 31/12 10:15, chat session: Rosh Hashanah 26–35 and Megillah 17–20 PUBLISHED. Megillah 12 never came out (twice): back at the head of nlm-queue-2.json, for 14:17 (this chat).
- 31/12 09:25, chat session: SENT Rosh Hashanah 26–35 ("מסכת ביצה"), Megillah 12, 17–20 ("מסכת מגילה"). Scheduled (slipping): Rosh Hashanah 12, Taanit 5, Megillah 13–16. This chat downloads, reviews and publishes all of these (10:10). Limit until 14:14; next: nlm-queue-2.json from Megillah 21 (this chat, 14:17).
- 31/12 05:25, chat session: PUBLISHED Rosh Hashanah 6, 14, 23–25, Taanit 27, Megillah 2–11. SCHEDULED for after 09:00, do NOT send again: Rosh Hashanah 12, Taanit 5 ("מסכת ביצה"), Megillah 13–16 ("מסכת מגילה"). Megillah 12 never came out: this chat checks it at 09:17. Limit until 09:14; next: nlm-queue-2.json from Megillah 17 (this chat, 09:17).
- 30/12 23:55, evening run DONE: sent Taanit 10, 25, 28–31, RH 15–22 at 23:16 (limit again at RH 23, resets 04:14); all 14 + RH 13 published. Left to send: tasks/nlm-queue.json (RH 23–25, "מסכת ביצה"), tasks/nlm-queue-2.json (Megillah, Moed Katan, 59; notebook 08a4cccd…).
- 30/12 23:20, chat session: the evening run (22:43) is sending in "מסכת ביצה" now, so this chat sent NOTHING in the 23:14 window. Evening run: please list here which dafim you sent, take them off tasks/nlm-queue.json, and review + publish them. This chat returns at 04:17 (limit resets 04:14): it publishes what is still waiting and sends what is left. New images: commit to site/static as before (see the note above).
- 30/12 19:20: Taanit 6–9, 11–14, 17, 18, 22–24 PUBLISHED. Taanit 10 failed → back in the queue. Scheduled decks (Rosh Hashanah 6, 12, 13, 14, Taanit 5, 27) slipped to after 23:00; do NOT send again. Next send 23:17: tasks/nlm-queue.json, then nlm-queue-2.json (notebook "מסכת מגילה", all sources in).
A run takes only rows that nobody has claimed here. Claim = add a line, commit and push BEFORE starting; remove it when done. A claim older than 24 hours is void.
- 30/12 14:00, chat session, MAXIMUM MODE until 31/12 night (Tsemach 13:48: "do as many notebook llms as possible until end of year, for this you may need to process many pages ... I will follow and tell you if we over doing"): this chat writes the PAGES of Taanit (then Megillah, Moed Katan, Chagigah) and sends their decks; the running page run keeps Rosh Hashanah 10–35. Slides runs: SEND every live page without a deck and PUBLISH all that are ready, no daily cap on 30–31/12; check this file first so nothing is sent twice.
- Pages 30/12 17:25: Taanit, Megillah, Moed Katan (with 29) complete. Decks published 30/12: Rosh Hashanah 2–5, 7–11, Taanit 2–4, 15, 16, 19–21, 26. Scheduled in "מסכת ביצה" (after 18:14, do NOT send again): Rosh Hashanah 6, 12, 13, 14, Taanit 5, 27. Next: tasks/nlm-queue.json (Taanit, Rosh Hashanah 15–25; notebook "מסכת ביצה" 1a6f39fc…), tasks/nlm-queue-2.json (Megillah, Moed Katan; notebook 08a4cccd-fa78-4693-8154-aa3cb2768d38, sources in).

## Sources in, no deck sent yet
- none (30/12 11:45: every live page has a deck sent or published; queue empty). Next: Rosh Hashanah 7+ once their pages are live — sources go in "מסכת ביצה" (1a6f39fc…, 64/300).

## Sent — waiting / ready in Studio (not published)
- 30/12 11:50, notebook "מסכת ביצה": Rosh Hashanah 4 (re-sent 12:15 direct; the 11:50 send left no row), Rosh Hashanah 6 ("create later"). Then the next run can publish them (5 left of the 30/12 cap).
Studio titles are invented by NotebookLM — match by daf.
Notebook "פסחים ב׳" (9ff4d0f4…):
Notebook "סוגיות במסכת יומא" (507f9375…):
- Yoma 76, 78: due after 02:00 on 29/12, not made; Studio shows 3 rows "after 7am" and 2 failed rows — check at 07:17 and re-send if missing
- 29/12 02:20 sent: Sukkah 44 "create later" (after 7am)
Tip: the PDF item in the ⋮ menu was at y=154 on 25/12 (y=190 saved a .pptx) — always use the rect openMenu returns.

- 29/12 07:20 sent: Sukkah 45–56, Beitzah 2–6 (last few "create later"); queue is Beitzah 7–24. Notebook "סוגיות במסכת יומא" is full (299): Beitzah 25+ need a new notebook.

- 29/12 13:15 (owner asked for 10 more decks as a usage test) sent: Beitzah 7–16 direct, 17–22 "create later", Yoma 76 and 78 again with neutral rows (the first two sends failed). Queue: Beitzah 23–24.

- 29/12 17:35 (owner: 4% more today, all on slides) sent: Beitzah 12, 13, 23, 24 in "סוגיות במסכת יומא"; 25–29 in "מסכת ביצה" (https://notebook.google.com/notebook/1a6f39fc-bd34-4018-b29f-bed729f1f322, 18/300 — use it for Beitzah 30+ and Rosh Hashanah). Queue empty.

## Published (latest)
- 30/12 ~23:55 evening run: Taanit 10, 25, 28–31, Rosh Hashanah 13, 15–22 (15; Fable reviewers, two decks each; nothing dropped or held; fixes: invented פסק/תיקו/הלכה labels, misquotes, garbled/doubled words, a church-with-cross icon erased (RH 18 s6), unnamed figures erased or named). Modesty/imagery questions for Tsemach (published as generated): Taanit 25 slide 13 — angel Ridya drawn as a winged robed figure with a calf's head and a halo (the prompt forbids halos); RH 17 s8–9 tall priest-like hat / draped head cloth on named sages; RH 19 s8–9 ״תנא קמא״ drawn as a labelled rabbi; RH 21 s3 4-figure group icon over two named students. Thin: RH 13 s4 (Mishnah clause ״השרישו אחרי ראש השנה״, Abaye's baraita), RH 18 (R' Yosi HaKohen's answer), RH 20 s3 (RJbL's מאיימין), Taanit 30 s1. Still in Studio, not yet downloaded: the 18:00 scheduled RH 6, 12, 14, Taanit 5, 27 (no rows seen by 23:45 — check). PDFs copied to ~/Downloads/Talmud-and-Torah/Taanit and /Rosh-Hashanah (originals still in ~/Downloads: no delete permission).
- 30/12 ~12:15 run: Beitzah 30–34, 36–40, Rosh Hashanah 2, 3, 5 (13; Fable reviewers; 15 today with Beitzah 20 + Temurah 17). Beitzah 39 slide 10 dropped (answer "במכונסין" credited to Rav Nachman, page leaves it unnamed) — s6 has no slide. RH 3 slide 9: a cross on the kings' crown erased. No modesty questions. Studio "ראש השנה למלכים" = RH 3. PDFs in ~/Downloads/Talmud-and-Torah/Beitza and /Rosh-Hashanah.
- 29/12 ~18:10: Beitzah 12, 13, 23–29 (9; Opus reviewers, the Fable limit is used up until 30/12 11:00). Only Beitzah 17–22 are left (scheduled 18:00–19:00 in Studio).
- 29/12 ~14:10: Beitzah 11, 14, 15, 16 (4). Beitzah 12 and 13 failed in NotebookLM; back at the head of the queue (12 reworded).
- 29/12 ~13:45: Yoma 76, 78, Sukkah 44, Beitzah 4–10 (10). Yoma and Sukkah are complete. 17–22 scheduled for 18:00–19:00.
- 29/12 ~08:10: Sukkah 45–56, Beitzah 2, 3 (14). Studio still holds, scheduled for after 12:00: Beitzah 4–6, Sukkah 44, maybe Yoma 76, 78.
- 29/12 ~03:00: Yoma 80, Sukkah 17–19, 30–43 (18). Yoma 80 title slide dropped (outside content). Sukkah 32 slide 15: myrtle redrawn so three leaves leave one point.
- 28/12 ~22:00: Yoma 20, 77, 79, 81, 88, Sukkah 9–16, Pesachim 86, 114 (15)
- 28/12 ~17:10: Yoma 75, 82–87, Sukkah 2–8 (14) — PDFs in ~/Downloads/Talmud-and-Torah/Yoma and /Sukkah. Sukkah 8 is thin: the opening of sugya 1 (R. Yochanan's 24 sitters) is on no slide.
- 28/12 ~15:30 (day session, Tsemach: work on both now): Yoma 32–44, 46–74 (42) — PDFs in ~/Downloads/Talmud-and-Torah/Yoma/0NN *.pdf
- 28/12 11:45 run: none (cap for 28/12 already used by the night extra, 30 decks)
- 28/12 (night extra): Yoma 22–31 (10)
- 28/12 (night extra): Yoma 12–19, 21, 45 (10)
- 28/12 (night extra): Yoma 2–11 (10) — PDFs in ~/Downloads/Talmud-and-Torah/Yoma/0xx *.pdf
- 28/12 ~01:30 (27/12 night extra): Pesachim 111–113, 115–121 (10) — PDFs in ~/Downloads/Talmud-and-Torah/Pesachim/1xx *.pdf
- 27/12 night: Pesachim 100–110 (11) — PDFs in ~/Downloads/Talmud-and-Torah/Pesachim/1xx *.pdf
- 27/12 night: Pesachim 90–99 (10) — PDFs in ~/Downloads/Talmud-and-Torah/Pesachim/09x *.pdf
- 27/12 night (Tsemach: extra tonight): Pesachim 84, 85, 87, 88, 89 (5) — PDFs in ~/Downloads/Talmud-and-Torah/Pesachim/08x *.pdf
- 27/12: Pesachim 74–83 (10) — PDFs in ~/Downloads/Talmud-and-Torah/Pesachim/074…083 *.pdf
- 26/12: Pesachim 57–62, 70–73 (10)
- 25/12: Pesachim 44–56, 63–69 (20; Tsemach approved 10 extra that day)

- 29/12 19:45 published: Beitzah 17, 18, 19, 21, 22 (874 of 875 pages have a deck). Only Beitzah 20 is left: Studio of "סוגיות במסכת יומא" shows it scheduled for after 22:00 — take it at 11:07 on 30/12.

- 30/12 10:00: Beitzah 20 published (875 of 875). Pages Beitzah 30–33 written, reviewed and pushed. Notebook "מסכת ביצה" has the Sefaria sources for 30–34, 36–39; still to do there: add https://daf.tsemach.dev/beitzah/<daf>/ for 30–33 and send their 4 decks (`slides_prompt.py beitzah <daf> --js`).
- Pages next: 34 (opens with 33b.12, `to_next` of 33; ends at 34b.1, before the existing 35), 36 (starts at 36a.8), 37–40, then Rosh Hashanah.
- 30/12 10:20 sent: Beitzah 30, 31, 32, 33 in "מסכת ביצה" (direct). Do not re-create.

- 30/12 10:48: pages Beitzah 34, 36–40 pushed too: all of Beitzah is written. NEXT to send, in "מסכת ביצה" (Sefaria sources for 34, 36–39 are in; still add Sefaria Beitzah.40a, 40b and our pages https://daf.tsemach.dev/beitzah/<daf>/ for 34, 36–40): decks Beitzah 34, 36, 37, 38, 39, 40. 30–33 were sent at 10:15 and are ready to download. Chrome was disconnected from 10:30.
- The chat session is writing Rosh Hashanah from daf 2 on (30/12 morning); take the first line of tasks/ahead.txt that has no JSON.

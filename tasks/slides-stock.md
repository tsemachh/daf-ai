# Slide-deck pipeline (stock)
Two stages (Tsemach, 25/12): SEND = make as many decks as NotebookLM allows until 2027-01-01; PROCESS = download, review, publish within the daily cap (10/day to 2027-01-04, 5/day after). No work on Shabbat (Fri 15:00 – Sat 18:00 Asia/Jerusalem).
Deck PDFs live in ~/Downloads/Talmud-and-Torah/<Masechet>/NNN <name>.pdf (see runbook 27/12).
Keep this file current every run: move rows between the sections, oldest first.

## CLAIMED — read first (one session at a time)
A run takes only rows that nobody has claimed here. Claim = add a line, commit and push BEFORE starting; remove it when done. A claim older than 12 hours is void.
- 28/12 15:05, day session (Tsemach, in chat; no publish cap today): PROCESS Yoma 76–81 and Yoma 20 / Pesachim 86 / 114 when they exist. SEND Yoma 88, those three re-sends, then Sukkah 9–19, 30–56 and Beitzah 2–9. Other runs on 28/12: if this line is still here, do nothing on decks and report so.

## Sources in, no deck sent yet
- Yoma 82–88 — notebook "סוגיות במסכת יומא" https://notebook.google.com/notebook/507f9375-aa47-4a34-ac60-3ca9b88417c9 (95/300; sources for Yoma 57–88, 88 has only 88a); send queue in tasks/nlm_queue.json (fetch via api.github.com contents with Accept: application/vnd.github.raw — raw.githubusercontent.com served a stale copy right after a push; drop entries once sent)

## Sent — waiting / ready in Studio (not published)
Studio titles are invented by NotebookLM — match by daf.
Notebook "פסחים ב׳" (9ff4d0f4…):
- Pesachim 86 — no Studio row with its daf found in "פסחים ב׳" on 27/12 night (titles invented — look again; re-send only if truly missing) (84, 85, 87–89 published 27/12 night)
- Pesachim 114 — no Studio row found by title on 27/12 night (like 86): look again, re-send if missing
- Yoma 20 — no Studio row (re-send); Yoma 2–19, 21–31 and 45 published 28/12
Notebook "סוגיות במסכת יומא" (507f9375…):
- Yoma 76–81 scheduled in Studio 28/12 (after 17:00–19:00)
- Next send: tasks/nlm_queue.json from Yoma 88 (sent 28/12 16:20 but no Studio row; row 3 reworded), then Sukkah 9; NotebookLM limit resets 28/12 21:14
- Sources for Sukkah 2–19, 30–56 and Beitzah 2–9 added to "סוגיות במסכת יומא" (507f9375…, 254/300) 28/12; queue: tasks/nlm_queue.json; re-sends (notebook "פסחים ב׳"): tasks/nlm_queue_resend.json
Tip: the PDF item in the ⋮ menu was at y=154 on 25/12 (y=190 saved a .pptx) — always use the rect openMenu returns.

## Published (latest)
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

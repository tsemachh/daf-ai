# Slide-deck pipeline (stock)
Two stages (Tsemach, 25/12): SEND = make as many decks as NotebookLM allows until 2027-01-01; PROCESS = download, review, publish within the daily cap (10/day to 2027-01-04, 5/day after). No work on Shabbat (Fri 15:00 – Sat 18:00 Asia/Jerusalem).
Deck PDFs live in ~/Downloads/Talmud-and-Torah/<Masechet>/NNN <name>.pdf (see runbook 27/12).
Keep this file current every run: move rows between the sections, oldest first.

## Sources in, no deck sent yet
- Pesachim 114–121 and Yoma 2–56 — notebook "פסחים ב׳" (9ff4d0f4-752a-4476-bba7-7d6d0a919003, 294/300 — full); send queue in tasks/nlm_queue.json (fetch raw from GitHub; drop entries once sent)
- Yoma 57+ — no sources yet: needs a new notebook

## Sent — waiting / ready in Studio (not published)
Notebook "ברכות ב׳" (8859f9af-6503-4494-a295-1c581d153902). Studio titles are invented by NotebookLM — match by daf.
- Pesachim 74 — "סיכום פסחים ע״ד"
- Pesachim 76 — "סוגיות פסחים ע״ו"
- Pesachim 75 (re-sent 26/12, first try failed silently), 77, 78 — sent 26/12 ~18:20
Notebook "פסחים ב׳" (9ff4d0f4…):
- Pesachim 79–89 — sent 26/12 ~18:40 (direct)
- Pesachim 90–95 — scheduled (יצירה בהמשך) 26/12
- Pesachim 96–110 — sent 26/12 ~19:20–19:40 (direct); 26/12 22:50 Studio there shows 28 finished decks
- Pesachim 111–113 — scheduled (יצירה בהמשך, "after 12am") 26/12 22:50
Tip: the PDF item in the ⋮ menu was at y=154 on 25/12 (y=190 saved a .pptx) — always use the rect openMenu returns.

## Published (latest)
- 26/12: Pesachim 57–62, 70–73 (10)
- 25/12: Pesachim 44–56, 63–69 (20; Tsemach approved 10 extra that day)

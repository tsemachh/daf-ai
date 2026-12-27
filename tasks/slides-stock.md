# Slide-deck pipeline (stock)
Two stages (Tsemach, 25/12): SEND = make as many decks as NotebookLM allows until 2027-01-01; PROCESS = download, review, publish within the daily cap (10/day to 2027-01-04, 5/day after). No work on Shabbat (Fri 15:00 – Sat 18:00 Asia/Jerusalem).
Deck PDFs live in ~/Downloads/Talmud-and-Torah/<Masechet>/NNN <name>.pdf (see runbook 27/12).
Keep this file current every run: move rows between the sections, oldest first.

## Sources in, no deck sent yet
- Yoma 32–56 — notebook "פסחים ב׳" (9ff4d0f4-752a-4476-bba7-7d6d0a919003, 294/300 — full); send queue in tasks/nlm_queue.json (fetch raw from GitHub; drop entries once sent)
- Yoma 57+ — no sources yet: needs a new notebook

## Sent — waiting / ready in Studio (not published)
Studio titles are invented by NotebookLM — match by daf.
Notebook "פסחים ב׳" (9ff4d0f4…):
- Pesachim 84–89 — sent 26/12 ~18:40 (direct) (79–83 published 27/12)
- Pesachim 90–95 — scheduled (יצירה בהמשך) 26/12
- Pesachim 96–110 — sent 26/12 ~19:20–19:40 (direct); 26/12 22:50 Studio there shows 28 finished decks
- Pesachim 111–121 — made (27/12 morning)
- Yoma 2–14 — made (27/12 ~07:00)
- Yoma 15–31 — sent 27/12 11:50–12:30; the last ~6 scheduled (יצירה בהמשך, after 6–8pm) — check studio(), do not re-create
Tip: the PDF item in the ⋮ menu was at y=154 on 25/12 (y=190 saved a .pptx) — always use the rect openMenu returns.

## Published (latest)
- 27/12: Pesachim 74–83 (10) — PDFs in ~/Downloads/Talmud-and-Torah/Pesachim/074…083 *.pdf
- 26/12: Pesachim 57–62, 70–73 (10)
- 25/12: Pesachim 44–56, 63–69 (20; Tsemach approved 10 extra that day)

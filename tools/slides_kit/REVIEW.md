# Deck review — one NotebookLM teacher deck against our daf page

You review ONE slide deck (Hebrew, RTL) made for a Daf Yomi study page. Work dir: `<W>` = this folder + `/<slug><daf>/`.
Inputs there: `deck.pdf`, `s-NN.png` (each slide at 1529x854, for reading), `i-NNN.png` (pdfimages output; slide n is
`i-{2*(n-1):03d}.png`, 1376x768 RGB — the files you patch). Our page: `/home/claude/daf-ai/data/<slug>/<daf>.json`
(sections = sugyot in order; steps hold the content; it is the source of truth, together with the Gemara quotes in it).
Rules file: `/home/claude/daf-ai/tasks/slides-brief.md` — read it first, it wins.

## What to do
1. Read the page JSON (titles, flow, steps of each section). Read every slide image (Read tool on `s-NN.png`); for dense
   text crop and enlarge with PIL and read word by word.
2. For each slide check:
   - Content vs our page: every statement attributed to the right sage / the right clause of the Mishnah; numbers and
     counts right; a box credited to one sage must not hold another sage's or the Gemara's answer; no invented
     "הלכה:" labels or rulings the page does not state; Gemara quotes not invented.
   - Text: typos, garbled words, a word doubled at a line wrap, reversed Hebrew.
   - Arrows that show order in time or logic must run right→left.
   - Imagery: a rabbi is drawn only if he is a party in the sugya AND his name is written beside him (else erase the
     figure); no Roman/Greek coins, emperor portraits, idols or statues; no unclothed figures or anatomy.
   - Intimate / modesty sugyot (עריות, ביאה, נידה, זב/זבה, יולדת/מפלת, body organs): normal review — the slide's text and
     opinion diagrams stay, exactly as for any other sugya (Tsemach approved this, 2026-12-01; see tasks/slides-brief.md).
     Never any nudity or anatomy drawing; a sensitive image goes to Tsemach for approval instead of being cut.
   - NO MODESTY CUTS WITHOUT APPROVAL (Tsemach, 2026-12-15): do not drop or erase anything for modesty. Put it under
     `ask:` instead; it is published as generated. Only real nudity is held out (also under `ask:`).
     Plain outline figures (pictogram silhouette, no clothes drawn, no anatomy) are fine — do not list them (Tsemach, 2026-12-16).
3. Fix what is certain, with `python3 ../patch.py i-XXX.png fN.png '<json>'` (run inside `<W>`): a list of
   `{"rect":[x0,y0,x1,y1],"mask":true|false,"text":"…","size":30,"weight":700,"align":"center|right|left","x":…,"y":…,"color":"#141414"}`
   in 1376x768 coordinates. `rect` is cleared (mask:true clears only dark text pixels and keeps the background texture —
   use it over gradients; mask:false fills the rect with the local background colour — use it to erase a figure or
   icon). `text` is optional (omit to only erase); pass Hebrew in normal logical order; `x` is the centre (center),
   right edge (right) or left edge (left); `y` is the top of the text. Measure positions from the image (numpy on dark
   pixels), do not guess. After each patch, crop the area, enlarge and LOOK at it; redo until it is clean.
   Several fixes on one slide go in ONE patch call (one output file per slide).
   If a slide cannot be fixed cleanly, or the content is doubtful and the page does not settle it: drop the slide.
   Scope (cost): fix content errors, wrong attributions, garbled or doubled words in real text, wrong-way arrows, and
   imagery-rule breaks (unnamed rabbis, female figures, coins/idols, nudity). LEAVE purely decorative flaws as they are —
   made-up letters in borders, margins or background patterns, odd fonts, decorative icons that break no rule. Do not
   spend patches on them.
4. Do NOT run slides_publish.py, git, or edit anything under /home/claude/daf-ai. Do not spawn agents.

## Reply (plain text, short)
- `map:` the slide → section map for slides_publish, e.g. `intro:1 s1:2-3 s2:4 s3:5-6 end:9` — keys are the page's real
  section ids in order ("סוגיה N" on a slide = the N-th section); title slide = intro, summary = end; every slide in exactly one group.
  The first sugya is always s1 (never s0), even if the deck has a separate overview slide — that slide goes to intro.
- `slides:` the number of `s-*.png` files; the map must cover every one of them (Pesachim 20: the last slide was missed).
- `thin:` main steps of the page (a named opinion, a clause of the Mishnah, the conclusion) that are on no slide, or none.
- `drop:` slide numbers to drop (or none). Never for modesty.
- `ask:` modesty concerns for Tsemach: `n: what, why` (or none); `hold:` slide numbers with real nudity (or none).
- `replace:` `n=<absolute path of fN.png>` for each patched slide (or none).
- One line per fix or drop: slide, what was wrong, what you did.
- Anything you were unsure of and left as is.

## Notes from earlier reviews
- patch.py's flat fill shows as a rectangle on gradient/parchment backgrounds, and mask:true can leave ghost outlines of
  coloured text. For erasing there, write your own small script in your work dir (cv2.inpaint, or interpolate from the
  rect's border) and use patch.py only to draw the new text (rect of zero size, or text only).
- English labels on a slide ("Rejected", "VS", "Funnel…") → replace with Hebrew or erase.
- Check dot grids / icon counts against the number they illustrate.
- "הלכה כ…" is fine only when the page itself says so.
- Several reviewers run at once and share the scratchpad: write every working file only inside your own `<W>` folder.
- The page JSON wins over the slide's own wording; slides are 1344x756 since 15/12 (patch.py takes the size from the image).
- (28/12) Modesty: only real nudity is held; clothed women are not listed. An invented קשיא / תיקו / הלכה / "פוסק" label is a content error: remove or reword it. A misquoted verse (even one letter) is an error too.
- (28/12) Write the reply to `<W>/review.txt`; `pub.py` reads its map / drop / hold / replace lines (all replacements on the `replace:` line, `n=/full/path`). The final message is one line per deck: number of fixes, and anything that needs a decision.

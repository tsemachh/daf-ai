# Checking a finished page against study aids collected after it was written
(Tsemach, 2026-12-27: go over the earlier material so that nothing is inaccurate or missing.)

Input per daf, in `/home/claude/daf-ai-sources/<slug>/<daf>/`: `aidcheck.md` (the page with patch paths, then the aids)
and `pack.md` (G = Gemara, S = Steinsaltz, R = Rashi, by segment). Read all of aidcheck.md; open pack.md only at the
segments in question (grep the segment number).

Go through the aids point by point and compare with the page. Look for, in this order:
1. **Wrong**: a statement given to the wrong sage, a question or proof aimed at the wrong opinion, a wrong conclusion
   (dismissed / stands / teiku), a case described wrongly (shape, measure, who, where), a halacha turned round.
2. **Missing**: a question, answer, proof, second version or opinion that is in the Gemara of this daf and not on the page.
3. **Unclear**: the page states the words but a learner would miss the reason or the case, and the aid (with Rashi) gives it
   in one clause. Only where it really matters. At most 3 per daf.

An aid is a pointer, not a proof. **Every change must be supported by G, S or R in pack.md.** Where the aid follows Tosafot or
another Rishon and the page follows Rashi, the page is right: leave it. Never copy an aid's wording. Nothing beyond the
sources, no graphic content; keep the page's style (Hebrew, short, plain, respectful). Most pages were reviewed already:
finding nothing is a normal result. Don't polish wording.

Write `/home/claude/daf-ai-sources/<slug>/<daf>/review.aids.json`:
`{"patches": [{"where","op","severity","why","new"}], "glossary": {}, "manual": []}`
- `where` = a path as printed in aidcheck.md (`s2.steps[3].body`, `s2.flow`, `quiz[4].e`). `op` = `replace` | `insert_after`
  (the latter only on `sN.steps[i]`, `new` = a whole step: tag, seg, type "", body, short; copy the shape of its neighbour in
  `data/<slug>/<daf>.json`). `severity` = `ERROR` (1) | `OMISSION` (2) | `UNCLEAR` (3).
- `new` = the full final text of the field with its markup: take the current field from `data/<slug>/<daf>.json`, since aidcheck.md
  drops `<b>`. Gemara quotes are ״<b>…</b>״.
- `why` must quote ≥3 consecutive words of G/S/R exactly as in pack.md, then a dash and the reason.
- When a step changes, change the `short`, `flow`, tables, statemap and quiz that repeat the same mistake, as their own patches.
- An `ERROR` also gets `"slide": true` when the mistake is one a slide of that sugya would repeat.
Edit nothing else. Never touch git.

**Second pass (a source that arrived later).** When told so, aidcheck.md holds the page as corrected and only the new aid (Rav Uri
Brilliant's lesson summaries: Hebrew, short, sometimes a later posek or his own remark — that is not page material). Same rules; write
`review.sinai.json` instead of `review.aids.json`.

**Printed commentary other than Rashi** (`extra_commentary.txt`, made by `tools/fetch_extra_commentary.py`): Rashbam on Pesachim 99b–121, the
Mefaresh and the Rosh on Tamid. It is a primary source like R and may be the support for a patch (quote it in `why`; write its name in the text:
רשב״ם / המפרש / הרא״ש). Where the page follows Steinsaltz or Rashi and the printed commentary explains otherwise: patch only if the page gives as
certain something the printed commentary contradicts; then give the printed commentary's explanation and name it.
Summaries of a whole masechet, where they exist, are in `<cache>/<slug>/summary_*.txt` (pointers only, like any aid).

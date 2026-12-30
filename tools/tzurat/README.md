# צורת הדף — where each sugya sits on the printed page

Pages: the Nehardea edition (הוצאת ספרים ח. וגשל, credited with a link on every page view) as served by
daf-yomi.com — text PDFs, one per amud. They cannot be fetched from the container; fetch them in the
browser and stage them (Bechorot: page id 4889 + 2·(daf−2) + {a:0, b:1} under `/Data/UploadedFiles/DY_Page/<id>.pdf`).

Per amud:

    python3 tools/tzurat/align_pdf.py <slug> <daf> <a|b> <page.pdf> <out-prefix>   # PDF text → words with segment numbers
    python3 tools/tzurat/publish.py  <slug> <daf> <a|b> <out-prefix>.png <out-prefix>.json   # → site/static/tz-… + data json "tzurat"

`align.py` is the older OCR route (tesseract) for scanned pages; `publish.py … vilna` sets the HebrewBooks credit for those.
Sections whose text is on the previous daf get no rectangles on this one — expected.

## Page ids (measured 2026-12-23)
`id = first + 2*(daf-2) + (1 if amud b)` under `/Data/UploadedFiles/DY_Page/<id>.pdf`, with first (= daf 2a) for:
berachot 1, shabbat 126, eruvin 438, pesachim 645, yoma 927, sukkah 1100, beitzah 1210, rosh-hashanah 1288, taanit 1355, megillah 1414, moed-katan 1475 (all done 30/12), chagigah 1530 (1226–1583 are in the bundle tzurat-1226-1610.bin in ~/Downloads), arachin 5008, temurah 5073, keritot 5138, meilah 5192, tamid 5192, middot 5192, niddah 5264.
885-926 is Shekalim. Kinnim (5232-5238) has no outlines: the print divides its amudim differently from Sefaria (print 22b = our 23a).
The files only open in the owner's Chrome: fetch a range there, save it as one bundle (lines "<id>.pdf <bytes>", a blank line, then the
bytes) and stage it from ~/Downloads. `ident.py` recognises each page by its own text, `run.py` aligns and publishes every amud that lacks one.

#!/usr/bin/env python3
"""nlm_queue.py <slug> <daf>... : write tasks/nlm-queue.json, the rows for sendLoop. Push it, then in the NotebookLM tab:
Q = await (await fetch('https://raw.githubusercontent.com/tsemachh/daf-ai/<commit>/tasks/nlm-queue.json')).json(); sendLoop(Q,0)
(raw.githubusercontent.com is readable from the notebook page; use the commit hash, since main is cached for 5 minutes)"""
import json, subprocess, sys
S, rows = sys.argv[1], []
ENDS_A = {'taanit': '31', 'moed-katan': '29', 'megillah': '32', 'rosh-hashanah': '35'}   # the masechet ends on amud a: there is no b source
for d in sys.argv[2:]:
    o = subprocess.run([sys.executable, 'tools/slides_prompt.py', S, d, '--js'], capture_output=True, text=True, check=True).stdout.strip()
    row = [f'{S}-{d}'] + json.loads('[' + o[o.index('(')+1:o.rindex(')')] + ']')
    if ENDS_A.get(S) == d: row[1] = [x for x in row[1] if d + 'b |' not in x]
    rows.append(row)
json.dump(rows, open('tasks/nlm-queue.json', 'w'), ensure_ascii=False)
print(len(rows), [r[1] for r in rows])

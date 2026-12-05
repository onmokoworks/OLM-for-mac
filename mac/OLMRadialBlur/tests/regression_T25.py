#!/usr/bin/env python3
"""Serial saved-outcome replay of every RadialBlur corpus (known reds retained)."""
import json, os, pathlib, re, subprocess, sys
ROOT=pathlib.Path(__file__).resolve().parents[3]
STATE=ROOT/'orchestra/state/T25-smart-route-mismatch-radialblur'
OUT=ROOT/'orchestra/reports/T25-smart-route-mismatch-radialblur-evidence'
STATE.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
results=[]
only=sys.argv[1] if len(sys.argv)>1 else None
for corpus in sorted({p.parent for p in (ROOT/'tests/fuzz_corpus').rglob('*.json') if p.parts[len(ROOT.parts)+2].startswith('radialblur')}):
 if only and corpus.name!=only:continue
 pressure=subprocess.check_output(['memory_pressure'],text=True)
 free=int(re.search(r'System-wide memory free percentage: (\d+)%',pressure)[1])
 if free<30:raise RuntimeError(f'memory blocked at {free}%')
 tag=str(corpus.relative_to(ROOT/'tests/fuzz_corpus')).replace('/','--')
 sizes={json.loads(f.read_text())['max_size'] for f in corpus.glob('*.json')}
 assert len(sizes)==1,(corpus,sizes)
 cmd=[sys.executable,'tools/fuzz/run.py','--plugin','radialblur','--replay',str(corpus),'--jobs','1','--case-timeout','120','--scratch',str(STATE/tag),'--report',str(OUT/(tag+'-replay.json')),'--size-sampler','odd-even-v1','--max-size',str(sizes.pop())]
 with (STATE/(tag+'.log')).open('w') as log:
  p=subprocess.run(cmd,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,env=dict(os.environ,TMPDIR=str(STATE)))
 results.append(dict(corpus=str(corpus.relative_to(ROOT)),command=cmd,exit=p.returncode,memory_free=free))
 (OUT/('regression-retry-exits.json' if only else 'regression-exits.json')).write_text(json.dumps(results,indent=2)+'\n')
 print(tag,p.returncode,flush=True)
sys.exit(1 if any(r['exit'] for r in results) else 0)

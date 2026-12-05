#!/usr/bin/env python3
"""Noise-popup controls for the T25 retained inputs; no reference mutation."""
import copy,json,os,sys,time,tempfile
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'tools/fuzz'),str(ROOT/'tools/emulation')]
from adapters.radialblur import Adapter
from core import load_corpus,evaluate
S=ROOT/'orchestra/state/T25-smart-route-mismatch-radialblur'
E=ROOT/'orchestra/reports/T25-smart-route-mismatch-radialblur-evidence'
os.environ.update(TMPDIR=str(S),TMP=str(S),TEMP=str(S))
a=Adapter(SimpleNamespace(main=Path('/Users/onmk/Documents/Projects/Personal/OLM as'),worker=Path.home()/'.cache/olm-emu/worker-F54c/aex-guest-worker',max_size=256,case_timeout=120))
a.routes=('smart',);a.oracle_routes={'smart':'smart'}
with tempfile.TemporaryDirectory(dir=S,prefix='controls-') as tmp:
 d=Path(tmp);deadline=time.monotonic()+900
 provenance=a.prepare(d,deadline);rows=[]
 for stem in ('ab18858afb75411545de86c7','403be984da1ad8593fa159b4'):
  c,_=load_corpus(ROOT/'tests/fuzz_corpus/radialblur_N02-nightly-20261025'/f'{stem}.json',a)
  for noise in (3,1,2):
   case=copy.deepcopy(c)
   next(p for p in case['parameters'] if p['slot']==25)['value']=noise
   result=evaluate(a,case,d,deadline)
   rows.append(dict(case=stem,noise_type=noise,result=result))
   print(stem,noise,result['routes']['smart']['status'],flush=True)
 (E/'controls.json').write_text(json.dumps(dict(provenance=provenance,rows=rows),indent=2)+'\n')

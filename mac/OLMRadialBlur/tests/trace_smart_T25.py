#!/usr/bin/env python3
"""Trace retained T25 Smart cases without changing their raw inputs or geometry."""
import json, os, struct, sys, time
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'tools/fuzz'),str(ROOT/'tools/emulation')]
from adapters.radialblur import Adapter
from core import load_corpus,sha
S=ROOT/'orchestra/state/T25-smart-route-mismatch-radialblur'
E=ROOT/'orchestra/reports/T25-smart-route-mismatch-radialblur-evidence'
S.mkdir(parents=True,exist_ok=True); E.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(S),TMP=str(S),TEMP=str(S))
a=Adapter(SimpleNamespace(main=Path('/Users/onmk/Documents/Projects/Personal/OLM as'),worker=Path.home()/'.cache/olm-emu/worker-F54c/aex-guest-worker',max_size=256,case_timeout=120))
for p in sorted((ROOT/'tests/fuzz_corpus/radialblur_N02-nightly-20261025').glob('*.json')):
 if p.stem not in ('ab18858afb75411545de86c7','403be984da1ad8593fa159b4'): continue
 c,_=load_corpus(p,a); d=E/p.stem;d.mkdir(exist_ok=True)
 for stale in d.glob('trace.json*'):stale.unlink()
 watches=[dict(id='context',function_rva=0xb150,register='rcx',size=64,occurrence=1),dict(id='polar',function_rva=0xb150,register='rdx',size=256,occurrence=1),dict(id='factor',function_rva=0xb150,register='r9',size=64,occurrence=1),dict(id='preaccum',function_rva=0xb150,register='rcx',dereference_offset=0x4210,size=256,occurrence=1)]
 watches += [dict(id='layer_getter',function_rva=0xd9d0,register='r9',size=128,occurrence=1),dict(id='builder',function_rva=0x8690,register='r9',size=280,occurrence=1),dict(id='entry_world',function_rva=0x6d10 if c['depth']==16 else 0x7d30,register='r8',size=128,occurrence=1),dict(id='world',function_rva=0x56f0,register='rdx',dereference_offset=8,size=128,occurrence=1),dict(id='source',function_rva=0x56f0,register='rdx',dereference_offset=0x98,size=c['geometry'][0]*c['geometry'][1]*16,occurrence=1),dict(id='params',function_rva=0x56f0,register='rdx',size=280,occurrence=1)]
 wp=d/'watches.json';wp.write_text(json.dumps(watches,indent=2)+'\n')
 a.env.update(AEXCOMPAT_RESIDENT_TRACE=str(d/'trace.json'),AEXCOMPAT_RESIDENT_WATCHES=str(wp))
 result,raw=a.oracle(c,S,time.monotonic()+130,'smart')
 assert result['status']=='ok',result
 saved=json.loads(p.read_text())
 assert sha(raw)==saved['result']['oracles']['smart']['raw_sha256']
 summary=dict(oracle=result,output_sha256=sha(raw),input_sha256=sha(c['pixels']),worker_sha256=sha(a.worker.read_bytes()))
 (d/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 print(p.stem,summary,flush=True)
 if (d/'trace.json').exists():
  t=json.loads((d/'trace.json').read_text())
  assert not t['trace_configuration']['unhookable_watches']
  w={w['watch_id']:w for w in t['memory_witnesses']}
  assert w['layer_getter']['before']['address']==w['entry_world']['before']['address']+1
  assert bytes.fromhex(w['layer_getter']['before']['hex'])!=bytes.fromhex(w['layer_getter']['after']['hex'])
  assert not any(bytes.fromhex(w['entry_world']['before']['hex']))
  source_before=b'\0'+bytes.fromhex(w['layer_getter']['before']['hex'])
  summary['source_before_rowbytes_width_height']=struct.unpack_from('<iii',source_before,32)
  assert summary['source_before_rowbytes_width_height'][1]==1
  summary['context_a8_before_builder']=hex(struct.unpack_from('<Q',bytes.fromhex(w['builder']['before']['hex']),0xa8)[0])
  summary['layer_destination']=w['layer_getter']['before']['address']
  summary['source_descriptor']=w['entry_world']['before']['address']
  summary['source_descriptor_zero_at_typed_entry']=True
  (d/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')

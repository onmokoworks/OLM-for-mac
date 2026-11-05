#!/usr/bin/env python3
"""Inventory saved Smart outcomes, separately retaining oracle-side refusals."""
import collections,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
counts=collections.defaultdict(collections.Counter); rows=[]; excluded=[]; n=0
for p in sorted((ROOT/'tests/fuzz_corpus').rglob('*.json')):
 d=json.loads(p.read_text()); plugin=d.get('plugin'); r=d.get('result',{})
 if not plugin:continue
 n+=1
 for route,v in r.get('routes',{}).items():
  if 'smart' not in route.lower():continue
  status=v.get('status');counts[plugin][status]+=1
  oracle=r.get('oracles',{}).get(route,r.get('oracle',{}))
  record=dict(plugin=plugin,file=str(p.relative_to(ROOT)),route=route,status=status,depth=d['case']['depth'],case=d['case'],first_difference=v.get('diff'),oracle=oracle,candidate=v)
  if status=='mismatch' or (status=='refusal' and oracle.get('status')=='ok'):rows.append(record)
  elif status=='refusal':excluded.append(record)
out=dict(scanned_cases=n,summary=dict(counts),cases=rows,excluded_non_mac_only_refusals=excluded)
p=ROOT/'orchestra/reports/T25-smart-route-inventory.json';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(scanned=n,summary=dict(counts),flagged=len(rows),excluded_refusals=len(excluded)),indent=2))

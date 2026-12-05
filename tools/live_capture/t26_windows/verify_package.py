"""Offline request validation. Does not claim AE execution or render acceptance."""
import hashlib,json,struct
from pathlib import Path
r=Path(__file__).resolve().parents[1]
sums=json.loads((r/'SHA256SUMS.json').read_text())
for n,h in sums.items():assert hashlib.sha256((r/n).read_bytes()).hexdigest()==h,n
m=json.loads((r/'manifest.json').read_text());assert len(m['cases'])==4 and len(m['renders'])==48
assert len({s['id'] for s in m['renders']})==48
for c in m['cases']:
 p={v['index']:v.get('value') for v in c['parameters']}
 radial=c['name'].startswith('RadialBlur');assert p[25 if radial else 16]==3
 assert p[26 if radial else 17]==2 and p[24 if radial else 15]>0
 assert len(c['parameters'])==(30 if radial else 21)
for n in ('input','noise'):
 b=(r/f'footage/{n}.png').read_bytes();assert struct.unpack('>IIBB',b[16:26])==(64,48,8,6)
assert (r/'footage/input.png').read_bytes()!=(r/'footage/noise.png').read_bytes()
print(f'PASS: {len(sums)} hashes, 4 complete parameter sets, 48 render requests, 2 RGBA8 footage files. AE execution pending.')

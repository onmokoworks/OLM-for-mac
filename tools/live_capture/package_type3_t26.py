#!/usr/bin/env python3
"""Build an AE-free, reproducible T26 request package from retained T18 metadata."""
import argparse,hashlib,json,shutil,struct,zlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--t18',type=Path,default=Path.home()/'.cache/olm-emu/fixtures/T18-mac-open-test');a=p.parse_args()
a.out.mkdir(parents=True,exist_ok=True)
for d in ('footage','tools','evidence','exports'):(a.out/d).mkdir(exist_ok=True)
template=Path(__file__).parent/'t26_windows'
for src in template.iterdir():shutil.copy2(src,a.out/('README.md' if src.name=='README_JA.md' else 'tools/'+src.name))
for name in ('compare_images.py','ae_decode.py','ae_native_io.py','test_compare_images.py'):shutil.copy2(a.t18/'tools'/name,a.out/'tools'/name)
shutil.copy2(a.t18/'requirements.txt',a.out/'requirements.txt')
def png(path,noise):
 def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b))
 rows=bytearray()
 for y in range(48):
  rows.append(0)
  for x in range(64):
   rgba=((x*29+y*47)%256,(x*13+y*31)%256,(x*7+y*17)%256,255) if noise else (x*255//63,y*255//47,(x*11+y*19)%256,64+((x*3+y*5)%192))
   rows.extend(rgba)
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',64,48,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b''))
png(a.out/'footage/input.png',False);png(a.out/'footage/noise.png',True)
t18=json.loads((a.t18/'aep_manifest.json').read_text());effects={}
for c in t18['projects'][0]['snapshot']['comps']:
 for l in c['layers']:
  for e in l['effects'].get('children',[]):
   if e['matchName'] in ('OLM RadialBlur','OLM Directional Blur'):effects[e['matchName']]=e
specs=[('RadialBlur','OLM RadialBlur',{1:1,2:[32,24],4:12,5:1,6:0,7:0,10:0,11:1,12:0,13:0,15:1,17:1,18:0,20:5,21:1,22:0,24:6,25:3,26:2,27:41,28:13,29:7}),('DirectionalBlur','OLM Directional Blur',{1:27,2:1,3:0,5:18,6:0,7:0,10:12,11:0,12:0,15:7,16:3,17:2,18:37,19:11,20:7})]
m={'schema':1,'status':'prepared_not_AE_executed','width':64,'height':48,'fps':24,'duration':2,'depths':[8,16,32],'cases':[],'renders':[],'oracle':'Native Windows AE CPU Software; require repeatability; stored exports do not prove internal PF-world exactness','aep_status':'Generate using tools/build.jsx under AE ownership','expected_aex_sha256':{'OLMRadialBlur':'ffbb1d0109671e3ea9b1a12cd1126f2c72f965197577a57cc602fb096414ccdb','OLMDirectionalBlur':'d3e5e4079a759d521dc7457ebf998487fe43b00f182a1e2f910b187936b6c06e'},'parameter_metadata_source_sha256':hashlib.sha256((a.t18/'aep_manifest.json').read_bytes()).hexdigest()}
for name,match,values in specs:
 params=[]
 for x in effects[match]['children']:
  if 'children' in x:continue # AE built-in compositing group, untouched default
  r={k:x[k] for k in ('index','name','matchName')}
  if x.get('state'):r['state']=x['state']
  else:r['value']=values.pop(x['index'])
  params.append(r)
 assert not values
 for mode in ('distinct','same_footage'):
  case={'name':name+'_'+mode,'matchName':match,'layer_mode':mode,'parameters':params,'animation':'none','standard_compositing':'AE defaults; captured in reopen snapshot'};m['cases'].append(case)
  for depth in m['depths']:
   for frame in (0,24):
    for repeat in (1,2):
     id=f'{case["name"]}_{depth}bpc_f{frame:02}_r{repeat}';ext='psd' if depth==32 else 'png'
     m['renders'].append({'id':id,'comp':case['name'],'depth':depth,'frame':frame,'repeat':repeat,'template':f'_HIDDEN X-Factor {depth}'+(' Premul' if depth!=32 else ''),'output':f'exports/{id}_[#####].{ext}'})
(a.out/'manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
sums={str(f.relative_to(a.out)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(a.out.rglob('*')) if f.is_file() and f.name!='SHA256SUMS.json' and '__pycache__' not in f.parts}
(a.out/'SHA256SUMS.json').write_text(json.dumps(sums,indent=2)+'\n');print(f'{len(m["cases"])} cases; {len(m["renders"])} requested renders; {len(sums)} hashed files; AEP generation pending')

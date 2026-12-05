#!/usr/bin/env python3
"""Read-only binary audit and unmodified T23 replay; no guest memory patches."""
import argparse, hashlib, json, struct, sys
from pathlib import Path
import pefile
import capstone
from replay_aex import replay

p=argparse.ArgumentParser();p.add_argument('--main',type=Path,required=True);p.add_argument('--capture',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--worker',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
ranges={'OLMRadialBlur':[(0x40f0,0x41cc),(0x8690,0x88ce),(0xd9d0,0xda9e),(0x19f20,0x19f6b)],'OLMDirectionalBlur':[(0x7158,0x717a),(0x411a,0x418d),(0x4eaa,0x4f1d),(0x5c3a,0x5cad),(0x7c7c,0x7d0b)]}
pins={'OLMRadialBlur':'ffbb1d0109671e3ea9b1a12cd1126f2c72f965197577a57cc602fb096414ccdb','OLMDirectionalBlur':'d3e5e4079a759d521dc7457ebf998487fe43b00f182a1e2f910b187936b6c06e'}
summary={'binaries':{}}
for name,spans in ranges.items():
 path=a.main/'plugins_2025'/(name+'.aex');pe=pefile.PE(str(path));md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_64)
 lines=[]
 for lo,hi in spans:
  for i in md.disasm(pe.get_data(lo,hi-lo),pe.OPTIONAL_HEADER.ImageBase+lo):lines.append(f'{i.address:016x} {i.bytes.hex():24s} {i.mnemonic} {i.op_str}')
 (a.out/(name+'.asm.txt')).write_text('\n'.join(lines)+'\n');summary['binaries'][name]=hashlib.sha256(path.read_bytes()).hexdigest()
 assert summary['binaries'][name]==pins[name], 'AEX identity drift'
try:summary['replay']=replay(a.capture,a.out/'replay',a.worker,a.main,120)
except ValueError as e:summary['replay']={'error':str(e)}
logs=list((a.out/'replay').glob('*/worker.stderr'));log=max(logs,key=lambda x:x.stat().st_mtime).read_text()
assert 'UC_ERR_WRITE_UNMAPPED' in log
crash=json.loads(log.split('crash_snapshot=')[1].splitlines()[0]);regs=crash['registers'];words=crash['stack_words']
# Getter frame 0x108 + return 8; builder frame 0x38 + return 8;
# Smart context = caller RSP+0x40. Slot A8 is at fault RSP+0x238.
context=regs['rsp']+0x190;slot=context+0xa8;value=words[(slot-regs['rsp'])//8]
assert regs['rip']==0x18000da65 and value==regs['rbp']==regs['rdx']==0xb00000003
summary['crash']={'reported_rip':hex(regs['rip']),'rsp':hex(regs['rsp']),'context_from_static_unwind':hex(context),'context_a8_address':hex(slot),'context_a8_value':hex(value),'copy_destination_rdx':hex(regs['rdx']),'getter_saved_destination_rbp':hex(regs['rbp']),'copy_source_param_rcx':hex(regs['rcx']),'first_static_store':'0x180019f24','copy_bytes':120}
summary['worker_sha256']=hashlib.sha256(a.worker.read_bytes()).hexdigest()
(a.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))

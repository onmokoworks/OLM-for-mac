#!/usr/bin/env python3
"""Use MAIN's existing pefile/capstone venv; read the original AEX in place."""
from pathlib import Path
import hashlib,pefile,capstone
ROOT=Path(__file__).resolve().parents[3]
aex=Path('/Users/onmk/Documents/Projects/Personal/OLM as/aex/OLMRadialBlur/Plugins/64/2025/OLMRadialBlur.aex')
assert hashlib.sha256(aex.read_bytes()).hexdigest()=='ffbb1d0109671e3ea9b1a12cd1126f2c72f965197577a57cc602fb096414ccdb'
pe=pefile.PE(str(aex));cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_64)
p=ROOT/'orchestra/reports/T25-smart-route-mismatch-radialblur-evidence/aex-disassembly.txt'
p.parent.mkdir(parents=True,exist_ok=True)
with p.open('w') as f:
 for start,end in ((0x40f0,0x4280),(0x8690,0x8930),(0x9360,0x9380),(0xd9d0,0xdab0),(0x19f20,0x19f80)):
  for i in cs.disasm(pe.get_data(start,end-start),pe.OPTIONAL_HEADER.ImageBase+start):f.write(f'{i.address:#x}: {i.mnemonic} {i.op_str}\n')
print(p)

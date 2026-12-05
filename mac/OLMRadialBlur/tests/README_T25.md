T25 diagnoses two retained Smart failures without changing production arithmetic
or blessing their corrupted reference input as a numerical oracle.

Run from the worktree:

```sh
python3 mac/OLMRadialBlur/tests/inventory_T25.py
python3 mac/OLMRadialBlur/tests/trace_smart_T25.py
python3 mac/OLMRadialBlur/tests/controls_T25.py
"/Users/onmk/Documents/Projects/Personal/OLM as/tools/emulation/.venv/bin/python" mac/OLMRadialBlur/tests/disassemble_T25.py
python3 mac/OLMRadialBlur/tests/regression_T25.py
```

The trace asserts that the original AEX output matches each saved reference,
that the Noise Layer getter destination aliases source descriptor + 1, and that
the typed render receives a zeroed descriptor. F54c is a prebuilt read-only
resident-watch worker. No guest memory or instructions are patched.

Expected controls: Noise Type 3 retains both mismatches; changing only that popup
to 1 or 2 yields four exact cases. Regression means saved-result preservation:
253 cases, Smart 251 exact / 2 mismatch, Classic 2 exact / 99 refusal / 152 mismatch.
The inventory is historical saved outcomes, not a fresh all-plugin regression.

Outputs go to orchestra/reports/T25-smart-route-mismatch-radialblur-evidence and
orchestra/reports/T25-smart-route-inventory.json. Scratch and build products stay
under orchestra/state/T25-smart-route-mismatch-radialblur. The scripts do not
perform native AE validation or a fresh Release/live-capture replay.

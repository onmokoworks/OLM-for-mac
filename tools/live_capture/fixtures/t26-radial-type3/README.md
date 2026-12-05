Unmodified T23 `radial-distinct-layer/captures/OLMRadialBlur-smart-eHgs7k`
from the T23 worktree report. 3x11 PF8 input and distinct Noise Layer.
The captured Mac output is retained for transport completeness, not declared a
Windows oracle. `capture.json` preserves its original build provenance/path.
Use `tools/live_capture/audit_type3_t26.py` with the retained T24 worker.
Expected: worker fails with WRITE_UNMAPPED, reported RIP 0x18000da65,
RDX/RBP/context+A8 = 0xb00000003. The audit itself exits 0 on this witness.

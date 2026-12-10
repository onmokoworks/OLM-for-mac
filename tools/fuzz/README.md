# Public-path random differential fuzzing

```sh
python3 tools/fuzz/run.py --plugin radialblur --n 2000 --seed 1 --jobs 4 --budget-minutes 30
```

Requires macOS arm64, Xcode command line tools, the existing AE SDK links
(`Headers`, `Util`, `Resources`) in MAIN, the original AEX in MAIN, and a retained
AEXCompat worker. Set `OLM_AEX_WORKER=/absolute/path/to/aex-guest-worker` or use
`--worker` to select an older worker. Generation defaults to
`~/.cache/olm-emu/worker-F55-timeout/aex-guest-worker` (F54c plus
`AEXCOMPAT_TIMEOUT_MICROSECONDS`), falling back to `worker-F46-pow` when F55 is not
built. Its SHA-256 is always recorded.

Workers before F55 stop every guest call after a fixed 20 s wall clock and report
it as "execution stopped before the guest returned". Heavy cases (for example
RadialBlur Smart C46/C49, 9-17 s) then fail at random whenever macOS schedules the
worker on an efficiency core. Adapters now pass `--case-timeout` to the worker as
`AEXCOMPAT_TIMEOUT_MICROSECONDS`; F55 honours it and reports a wall-clock stop as a
timeout (`budget`), older workers ignore it. To replay a saved corpus without the
20 s limit, pass `--worker ~/.cache/olm-emu/worker-F55-timeout/aex-guest-worker`:
on 2026-12-05 that replay matched all 2998 saved corpus cases. Replay retains the saved
hash-bound worker unless `--worker` explicitly overrides it. `--main` overrides the automatically detected MAIN
checkout. Assets are read in place. Production source comes from this worktree.

The runner reuses the RadialBlur public probes' parameter serializer, Point API
conversion, SDK EffectMain harness and compiler helper. The generator reads legal
ranges, defaults and popup choices from the existing captured AEX declarations
and checks them against live PARAMS_SETUP. It samples sparse and dense changes,
small/degenerate and occasional up-to-256 geometries, all three depths, random
SDR pixels, transparent/semitransparent alpha, and PF32 HDR/signed/NaN/inf bits.
PF16 SDR uses AE's 0..32768 units. PF_Fixed Point sampling covers -1..2 frame extents;
Angle sampling covers +/-720 degrees. These are bounded legal subsets, not a claim
of exhaustive input coverage. Noise Layer is None; the Layer popup is still sampled.

Each case runs the original AEX's CPU Smart path under Unicorn, then production
Mac Classic and Smart in the fake SDK host. Mac worlds have independently random
byte padding (including odd strides); AEX session worlds are packed. Compare only
active raw ARGB bytes, including NaN payloads and signed zero. No tolerance.
Source, AEX, worker, harness, generator and calibration hashes accompany results.
Host math imports and six matching calibration cases do **not** establish native
Windows UCRT or AE equivalence. Signature clusters are not proven causes.

Reports go to `reports/fuzz/radialblur_YYYYMMDD.json`; counterexamples go to
`tests/fuzz_corpus/radialblur/`. `--report` and `--corpus` override destinations
inside the worktree. Rerunning the same date overwrites that report. An explicit
corpus directory lets campaigns stay separate. Each mismatch gets bounded greedy
reduction: crop geometry (scale Center), restore/default or halve controls, simplify
pixels. Every accepted reduction must preserve all initially mismatching routes.
The report records attempts/outcomes; reductions are not guaranteed globally minimal.
The public session pair exposes no corresponding intermediate stages, so RadialBlur
records raw diff counts and the first differing word. It does not infer a stage.

Corpus JSON embeds compressed input up to 32 KiB; larger inputs regenerate from the
seed and accepted operations. No large images or binaries are saved. Replay:

```sh
python3 tools/fuzz/run.py --plugin radialblur --replay tests/fuzz_corpus/radialblur/CASE.json --report orchestra/state/T02-fuzz-framework-radialblur/replay.json
OLM_FUZZ_INTEGRATION=1 python3 tools/fuzz/test_framework.py
```

Pass a directory to `--replay` to verify every corpus JSON. Replay uses each file's
provenance `worker_path` after validating `worker_sha256`, and inherits its
`case_timeout_seconds` (10 seconds when absent). Missing workers or bindings and
hash mismatches fail before any build, naming the corpus file. An explicit
`--worker` overrides the recorded worker and hash check; `--case-timeout` overrides
the recorded timeout independently. Environment/default workers apply only to new
campaigns. Mixed corpora are grouped by worker and timeout, with one build per group;
reports record each group's provenance and each replay's group index.
Replay exits nonzero if raw hashes/statuses differ. Tests without the environment
flag skip the real worker integration test. Seed+index determine cases independently
of job completion order. Wall budgets can change which cases finish or how far
shrinking gets. `--case-timeout` defaults to 10 seconds per subprocess;
`--shrink-attempts 32 --shrink-seconds 10` bound each reduction. `--jobs` limits
concurrent subprocesses; the campaign deadline includes build/calibration and kills
process groups. Partial reports retain completed/attempted rows. Pixel mismatches
exit zero (measurement succeeded); setup/framework errors exit 2. AEX rejects and
budgets, Mac refusals/budgets/errors, and uncompared outputs have separate counters.
A public Mac error does not reveal whether its internal cause was a work budget or
unsupported controls; the original PF_Err is retained without inventing a reason.

Timeout cleanup falls back to killing the child PID when necessary and bounds
pipe draining to one additional second. A missing group is harmless only after
the child has been reaped; an EPERM probe does not prove the group is gone.
Unconfirmed cleanup is retained as row `status: unresolved`, with `reason` and
`unresolved_cleanup` diagnostics (including PID), and counted in `unresolved_cases`.
During shrinking, it stops reduction and preserves the last completed comparison
and corpus; completed route classifications are unchanged. These recorded lifecycle
failures do not turn a measured campaign into a framework exception/exit 2.

Scratch is confined to this worktree's `orchestra/state/T02-fuzz-framework-radialblur/`
(or `--scratch` under `orchestra/state/`), never `/tmp`. Child TMPDIR follows it.
Each replay uses a fresh disposable directory, including the worker's exclusive
sidecars. Build outputs and case worlds are deleted on completion. Admission rejects
scratch already above 4 GiB; at most 32 bounded 256x256 cases are live at once.

## RadialBlur measurement switches

Both are off by default and change only the candidate build; the AEX oracle and
the generated cases are unchanged.

- `OLM_RADIAL_CANDIDATE_BYPASS="tag1,tag2"` prepends a compile-time
  `OLM_RADIAL_EXPERIMENT_BYPASS` definition so the named admission guards fall
  through instead of returning. Tags are the bare `OLM_RADIAL_REFUSAL` tags,
  for example `unadmitted-zoom-profile`.
- `OLM_RADIAL_CANDIDATE_SANITIZE=1` builds the candidate with the probe's
  existing `-fsanitize=address,undefined` flags and records sanitizer reports in
  each route result under `sanitizer`.

The default build (no variables) is the production behavior; replay the saved
corpus after touching the switch.

## Add a plugin

Write only `tools/fuzz/adapters/NAME.py` exporting `Adapter(options)`. Implement
`name`, `generator_version`, `routes`, `max_size`, `prepare(scratch, deadline)`
(return provenance), `defaults(w,h)`, `generate(seed,index)`,
`oracle(case,dir,deadline,route=None)` with explicit `oracle_routes` ownership, and
`candidate(case,dir,route,deadline)` (return status
metadata plus raw bytes). Cases carry `parameters` with slot/kind/value, `geometry`,
`depth`, `pixels`, `seed` and `index`. Implement `resize(cropped_case,old_geometry)`,
`simple_pixels(case)`, and `first_stage(...)` (return None if paired stages are
unavailable). Use `core.command` for bounded subprocesses and the existing plugin
helpers for public parameter units/ranges. The shared runner owns comparison,
shrinking, clustering, corpus and scheduling; no plugin registry edit is needed.

## Additional public adapters (T04)

All nine adapters use the existing `tools/emulation/` public replay hosts and
original-AEX session transport. They compile worktree production code with `-O2
-fno-fast-math -ffp-contract=off`; no numerical test seam or internal worker bypass
is enabled. Original AEX files and SDK assets remain in MAIN. Adapter modules:

| `--plugin` | Original owner | Mac public host | Scope notes |
|---|---|---|---|
| `olmdirectionalblur` | Classic / Smart | real SDK | Recovered fixed sliders; declared Noise Type 1..2, no independent layer |
| `olmcolorkey` | Classic / Smart | real SDK | All 25 color groups; mixed matching and independent pixels |
| `olmsmoother2` | Classic no-write / Smart | retained CLI SDK shim | Key, smoothing, version, gamma, five gamma colors; Classic refusal retained |
| `olmkirakira` | Classic / Smart | real SDK | Default ramp handles; recovered native raw-fixed Rotation → Mac degrees |
| `olmblur` | Classic / Smart | real SDK | All five controls; fixed Smoothness; host copy preserves inactive padding |
| `colorkeep` | Classic / Smart | real SDK | All 100 colors; counts include 1/4/5/99/100 and random values |
| `olmdistancegradation` | Classic / Smart | retained SDK shim | All 12 public controls; no field/compose bypass |
| `olmsmoother` | Classic | retained CLI SDK shim | Exactly the three v1 controls; original does not advertise Smart |
| `olmtoondilate` | Classic no-write / Smart | real SDK | Radius 0..100; Classic is an intentional successful no-op |

Run each independently, in the requested order, for example:

```sh
python3 tools/fuzz/run.py --plugin olmcolorkey --n 300 --seed 1 --scratch orchestra/state/T04-fuzz-adapters-all-plugins
python3 tools/fuzz/run.py --plugin olmcolorkey --replay tests/fuzz_corpus/olmcolorkey --scratch orchestra/state/T04-fuzz-adapters-all-plugins --report orchestra/state/T04-fuzz-adapters-all-plugins/colorkey-replay.json
OLM_FUZZ_INTEGRATION=1 TMPDIR="$PWD/orchestra/state/T04-fuzz-adapters-all-plugins" python3 tools/fuzz/test_adapters.py
```

The new sampler covers sparse/dense controls, all three depths, degenerate and
occasional up-to-256 dimensions, SDR alpha endpoints, and PF32 HDR/signed/nonfinite
bits. Angles use a bounded legal +/-720-degree subset. KiraKira additionally
weights small single/multiple rays and native raw-angle values from its existing
public helper. ColorKey and ColorKeep include palette-member pixels as well as
independent pixels. PF16 sampling uses 0..32768; extended uint16 is not sampled.
For ColorKey, Smoother2, OLMBlur, and Smoother v1, the reused host shares one random
padded stride between input and output; other new hosts use independent strides.
All AEX session worlds remain packed. Native UI, custom ramps, selected layers,
ROI, downsample, and native AE/UCRT are outside these campaigns.

`declarations/*.json` holds hash-bound original `PARAMS_SETUP` snapshots; every
successful oracle session checks its live declarations against the snapshot.
Ranges are the original builder's recovered ranges, not guessed from UI labels.
Two builders have defaults outside their own bounds: KiraKira Gain is about 0.1
with a minimum of 1, and DistanceGradation In/Out is 0 with a minimum of 1. The
snapshot preserves these anomalies; generation and shrinking use the legal
minimum. KiraKira's declared Blur Mode range is 1..3 even though other historical
probes exercise serialized value 4. Review drift before explicitly recapturing:

```sh
python3 tools/fuzz/capture_declarations.py --plugin olmcolorkey --aex-name OLMColorKey --scratch orchestra/state/T04-fuzz-adapters-all-plugins
```

Corpora now have a default `--corpus-max-bytes 2000000` cap, enforced across
concurrent writers. A full corpus never drops measurements: omitted files have
`corpus_retained: false` and `corpus_omission: "byte cap"` in the campaign row.
Existing files count against the cap. No pixel counterexample is invented for a
campaign with no mismatches; those directories contain a short README instead.

Two interpretation boundaries matter in the first measurements:

- Smoother v1 uses the original Classic owner. The retained worker cannot allocate
  its PF16 legacy deep worlds; PF32 is not advertised by the AEX. These are AEX
  rejects, and successful Mac outputs remain **uncompared**. No emulator was built.
- ToonDilate's Classic handler intentionally returns success without rendering,
  matching the original legacy owner's documented no-op. F17 checks each
  destination against its own initial fill and records `no_write` separately.
  Historical destination-vs-AEX-Smart differences were cross-route comparisons.

`test_adapters.py` checks reproducible legal cases, builder anomalies, geometry,
concurrent corpus retention, and (with integration enabled) the existing KiraKira
Mode-1 5x3 public anchor at all three depths. Both Mac routes retain the recorded Smart output hashes; original Classic
returns zero-filled destinations on these anchors, so its route verdict is a
mismatch. This anchor establishes
transport on those inputs; it does not generalize KiraKira's admission boundary.

F17 route ownership: the shared public and RadialBlur adapters request original
Classic and Smart independently. `result.oracles[route]` is authoritative for
that Mac route, including rejection, hash and no-write semantics. The historical
`result.oracle` field remains the primary (Smart) reference for old diagnostic
consumers only; it must not be used to compare Classic. Summary `aex_classic_*`
and `aex_smart_*` counters distinguish their failures; legacy `aex_*` is primary.
Smoother v1 exposes only original Classic: both Mac wrappers explicitly bind to
that owner, retaining its existing single-oracle serialization and corpus.

ToonDilate and Smoother2 Classic are declared no-write commands (T04/T08 static
and public-selector evidence). Their AEX destination must remain initially zero.
A successful Mac call must retain its own host's initial destination bytes;
`no_write` is counted separately from numerical `exact`, and writes become
`no_write_violation` retained by the reducer. Smoother2's current Mac refusal
remains a refusal. This is final destination preservation, not a trace proving
that no intermediate store executed, and is not native AE buffer semantics.

`legacy_campaign_F17.py` reproduces the pre-F17 comparator from the fixed base
commit for controlled before/after measurements only. `rebaseline_corpus.py
--route-correction` permits changed Classic verdicts only with identical Mac
hashes and explicit matching-route provenance, validates all entries before
writing, and retains the complete prior result. It rejects changed Smart results,
changed candidate bytes, transient oracle budgets and invalid oracle invariants.

`rebaseline_corpus.py --production-rebaseline TICKET` applies the production
transition policy: allow changes to exact, mismatch to mismatch/refusal, and
refusal metadata changes. Reject exact to non-exact, changed exact hashes,
refusal to mismatch, oracle drift, and changed route sets. The complete report
is checked before any writes. Updated cases append their previous result and
provenance to `rebaseline_history` and adopt their replay group's provenance.
Review every corpus belonging to a plugin before using this option; a forbidden
transition in one corpus blocks rebaselining that plugin's other corpora too.

### Opt-in full-comp size sampling (T15b)

`--size-sampler odd-even-v1 --max-size W --size-max-height H` samples width and
height independently, with independent near-50/50 parity draws, tiny/prime
anchors and several size bands. Omit `--size-max-height` for the same ceiling on
both axes. Combine with `--geometry realistic` for the existing realistic-v1
ROI, padding, aspect and downsample contract. This preserves the legacy random
stream and default generator; neither option changes existing replay inputs.
The opt-in bound is at most 4096; the retained F52c session itself currently
accepts at most 1920x1080, and expensive settings can time out much earlier.

Corpus files retain the size sampler and height ceiling for procedural replay.
Use the corpus `--max-size` on replay (and `--size-sampler odd-even-v1` when that
bound exceeds the legacy CLI maximum of 256). Embedded inputs remain authoritative.
`tools/fuzz/sweep_T15b.py --plugin NAME --jobs 1` calibrates the cached F52c worker,
runs seeds 2026/2027 n150, reduces first failure witnesses without changing their
symptom class, and saves a separate `T15b-odd-even-realistic` corpus set. Its
calibration ceiling is measured for its documented workload, not a guarantee
that every setting completes. Results and provenance go to `T15b-evidence`;
logs/builds belong in the ticket's scratch directory. It never changes production
code or acceptance rules. Standard `run.py --replay` remains the replay verifier.

## Overnight runner (N01)

Start from any directory; paths are resolved relative to this worktree:

```sh
tools/fuzz/nightly.sh --hours 7 --jobs 2
# Required short smoke, with the shared-machine concurrency limit:
tools/fuzz/nightly.sh --hours 0.25 --jobs 1
python3 tools/fuzz/nightly_summary.py orchestra/state/nightly/20261025
PYTHONDONTWRITEBYTECODE=1 python3 tools/fuzz/test_nightly.py
```

The runner visits all ten adapters in order for each of `default`, `realistic`,
`realistic-v2`, then `realistic` plus `odd-even-v1`. The last sampler reads each
plugin's `maximum` and `height_maximum` from its committed T15b summary. Each
campaign has a ten-minute wall budget (including preparation and shrinking), a
100,000-case safety ceiling, and a fresh seed hashed from the start date/time and
campaign ordinal. The final campaign uses only the remaining overnight budget.
Repeated invocations on the same date resume at the next plugin/sampler slot.
`--jobs` is a ceiling: this implementation deliberately runs serially, even with
`--jobs 2`, so only one emulator or build process is active at a time. It selects
Smart only, or Classic for Smoother v1, before preparation and every evaluation.
The existing adapters select/build Mac source hosts; reference workers are read
from the cache and never rebuilt. Worker/source hashes are retained in reports.

Everything generated by the runner lives under `orchestra/state/nightly/YYYYMMDD/`.
Reports checkpoint counts after every case; bounded greedy reductions retain one
M/R witness per plugin, sampler and failure signature for that date. A refusal is
R only if the same-route AEX succeeded. Shrinking preserves that failure signature;
it does not claim a globally minimal witness. Summary first-difference/status
fields refer to the retained reduced witness. "New" means new in that nightly
directory, not a repository-wide novelty claim. Witnesses use the normal fuzz
corpus schema but record only the contract route; replay tooling must select the
same route when comparing the complete saved result object.

Before campaigns and cases, `memory_pressure` must report at least 30% free;
otherwise the runner pauses, still respecting the deadline. An unreadable memory
report fails closed. Scratch is removed after each campaign, including errors and
Ctrl-C. The runner stops admitting cases at 1.8 GB retained-plus-scratch usage,
reserving space below 2 GB for the current bounded case and final reports. It
never deletes prior reports/witnesses to make room. The date directory is locked
against simultaneous runs. Scratch left by an external SIGKILL is reported for
inspection rather than removed while a child might still be using it.

Ctrl-C cancels the active subprocess through the existing process-group cleanup;
the normal deadline bounds every evaluation and build. Summaries distinguish E/M/R/U
and list setup errors separately. Empty rows are untested, not exact. These are
CPU AEX emulator versus Mac fake-host measurements, not native AE equivalence.
The committed 15-minute example is `orchestra/reports/N01-evidence/smoke-summary.md`.

The optional integration test executes one case for each of the 40 plugin/sampler
cells, using real retained workers and source hosts (serially):

```sh
OLM_NIGHTLY_INTEGRATION=1 PYTHONDONTWRITEBYTECODE=1 python3 tools/fuzz/test_nightly.py
```

It checks routing and lifecycle, allowing measured M/R/U outcomes. The normal
unit tests also verify SIGINT cleanup with a real separate child process group.

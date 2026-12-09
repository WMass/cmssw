# D* ALCARECO integration after PR #54

Base: WMass/cmssw `from-CMSSW_10_6_17_patch1`, merge commit
`83b1e3bc9dd086ff6e119c0d571ce696962b9e00` (PR #54).

## Selection

The raw prefit envelope is the previously tested wide-envelope configuration:

| Quantity | Lower bound | Upper bound |
| --- | ---: | ---: |
| Raw D0 mass | 1.70 GeV | 2.03 GeV |
| Raw D* mass | 1.83 GeV | 2.22 GeV |
| Raw DeltaM | 0.140 GeV | 0.180 GeV |

Mass bounds are strict for both the track selector and candidate producer.
The existing basic cuts are unchanged: highPurity tracks, pt > 0.35 GeV,
-3.5 < eta < 3.5, nHitMin = 0; K/pi thresholds of 1.0 GeV and soft-pion
threshold of 0.35 GeV. Existing daughter-threshold boundary semantics remain
unchanged. K/pi have opposite charges; the soft pion has the hard pion's charge.
There is no fit, isolation or topology cut in this ALCARECO selection.

All passing candidates are allowed. The stored track collection contains each
source track once, but different candidates may share tracks. No highest-pt-only
candidate requirement or candidate-disjointness requirement is introduced.

## Candidate persistence and configuration

Candidates now consume the saved `ALCARECOTkAlDstToD0Pi` tracks, not discarded
`generalTracks`. Their daughter order remains K, hard pion, soft pion. The mother
retains the signed daughter-charge sum, so D*- has both charge -1 and PDG ID -413.

`DstToD0PiSelection_cff.py` derives candidate cuts from the selector. After any
process-level changes to selector cuts, call:

```python
from Alignment.CommonAlignmentProducer.DstToD0PiSelection_cff import synchronizeDstToD0PiSelection
process = synchronizeDstToD0PiSelection(process)
```

The RAW-to-ALCARECO example uses `process.OutALCARECOTkAlDstToD0Pi.outputCommands`
instead of an old generated list. This preserves the merged track/extras/hits/
clusters, originalIndex map, candidates, three dE/dx maps, beam spot and trigger
content. Optional MC truth still uses the upstream
`Alignment.CommonAlignmentProducer.CustomiseMCJpsiX.keepMCTruth` customisation.
Historical external campaign configs with literal output lists must be regenerated
or updated before production; they are not changed automatically by this branch.
The existing transient/CVH ntuplizer track label is unchanged.

## Local verification

Run `cmssw-el7`, enter the integration release's `src` directory and run `cmsenv`.

```bash
scram b -j 4
python Alignment/CommonAlignmentProducer/test/testDstAlcaConfiguration.py
SCRAM_TEST_PATH=$PWD/Alignment/CommonAlignmentProducer/test bash Alignment/CommonAlignmentProducer/test/testDstAlcaPersistence.sh
```

The persistence test writes and reopens an EDM file after dropping its source
tracks. It checks both charge conjugates, strict raw windows, saved-track product
IDs, daughter PDG IDs, unique source indices, extras and hit availability, and exact
selected-track closure against `AlignmentTrackSelectorModule`. The synthetic
fixture contains two physical two-body D* decays plus deliberately rejected
low-quality/low-pt tracks; it is a regression fixture, not generated CMS MC.

For an existing ALCARECO fixture with process name RECO:

```bash
cmsRun Alignment/CommonAlignmentProducer/test/testDstAlcaPersistence_cfg.py inputFiles=file:/absolute/path/TkAlDstToD0Pi.root inputTracks=ALCARECOTkAlDstToD0Pi::RECO maxEvents=25 outputFile=/tmp/dst_alca_data_reskim.root
python Alignment/CommonAlignmentProducer/test/checkDstAlcaPersistence.py /tmp/dst_alca_data_reskim.root
```

A re-skim validates persistence and selector closure only. It cannot measure the
acceptance of widened cuts on tracks/events already removed from its input.
Fresh-input full-stream pilots are described below. These small tests establish
technical integration and selection closure, not a precision efficiency study.

## Verified results (2026-12-01)

- `scram b -j 4` built the production plugins and regression-test plugin.
- All four configuration tests passed.
- Synthetic write/reopen: 3 events, 6 candidates (3 per charge), 18 stored tracks.
- Local SingleMuon ALCARECO re-skim: 25 events, 157 candidates (81 positive,
  76 negative), 337 unique stored tracks, 4,758 readable hits and 4,613 readable
  cluster references. The selected track momenta exactly matched the legacy
  selector on the same input and cuts.
- The complete RAW-to-ALCARECO wrapper imported successfully with `edmConfigDump`;
  its expanded candidate cuts and output content match the configuration above.
- These are not fresh RAW/RECO acceptance or performance measurements. No CRAB
  task was submitted and no transient/CVH ntuplizer code was modified.

## Fresh-input full-stream pilots (2026-12-01)

The MC pilot reconstructed the 49 events in the cached private D* HLT file
`DStarToD0Pi_D0KPi_TuneCP5_HLT.root` under the original
`106X_mcRun2_asymptotic_v13` conditions. The data pilot reconstructed 50 events
from SingleMuon Run2016G RAW run 279654 using `106X_dataRun2_v27`.
Both used two threads and the full merged D* stream, with optional upstream
`keepMCTruth` enabled only on MC.

| Check | D* MC | SingleMuon data |
| --- | ---: | ---: |
| Input events | 49 | 50 |
| Selected events | 48 | 49 |
| Passing raw candidates | 4,219 | 3,989 |
| Unique stored tracks, summed over events | 4,519 | 5,024 |
| Readable stored hits | 63,198 | 69,779 |
| Readable cluster references | 61,426 | 67,634 |
| Finite projected dE/dx values (three maps) | 13,557 | 15,072 |
| Saved HLT trigger objects | 6,907 | 1,698 |
| cmsRun exit status | 0 | 0 |

The legacy selector ran independently on the same unselected generalTracks with
the same wide cuts. Its accepted event IDs and selected track momenta and charges
agree exactly with the new selector. Both output files pass
`checkDstAlcaPersistence.py --process RECO --baseline legacy_selection.root`
and `checkDstAlcaFullStream.py` (with `--mc` on MC).

The MC output also has pruned/packed generator particles, slimmed pileup,
pruned simulation tracks/vertices and D*/D0 truth. All twelve tracker simulation-hit
collections and the SimTrack-to-pruned-generator association are readable; 7,443
tracker simulation hits are retained. The pruned record contains
58 D* and 94 D0 entries across the 48 selected events; these are particle-record
counts, not counts of distinct truth-matched candidates.

Initial attempts spent several minutes inside Frontier conditions I/O. A single
retry using the site's configured FNAL backup proxy completed successfully with
the same tags and snapshots. This transport override is confined to the local
validation wrapper, not the production fragments. End-to-end wall times were
8m15s (MC) and 8m28s (data), dominated by cold conditions initialization; maximum
RSS was 3.38 GiB and 3.26 GiB respectively. The validation additionally ran a
duplicate legacy selector, so these are not production throughput benchmarks.

Generated configs, pilot-only closure outputs and validation logs are under
`/work/submit/emanca/DstAlcaIntegration/validation/{mc_pilot,data_pilot}`. The
additional legacy output is only a test artifact, not a new production stream.

## Downstream transient/CVH smoke tests

The existing `CMSSW_10_6_26` `runGlobalCorRecD0FromSelectedAlca.py` was run on
10 selected events per new ALCARECO file. The existing diagnostic flags
`noFitMassWindowDiagnostic=1 matchWideAlcaEnvelopeDiagnostic=1` matched the widened
raw envelope and disabled fitted-mass windows while preserving the existing
transient-fit quality requirements and CVH implementation. No ntuplizer source
or production config was edited.

| Check | D* MC | SingleMuon data |
| --- | ---: | ---: |
| Processed selected ALCARECO events | 10 | 10 |
| Triplets passed downstream by transient selector | 7 | 26 |
| Final ntuple rows | 7 | 25 |
| Rows with valid D0 CVH fit | 7 | 25 |
| Rows with soft-pion CVH / three-refitted-track D* quantities | 6 | 21 |
| Rows with finite, dimensionally consistent K/pi and D0 Jacobians | 7 | 25 |
| Rows with populated D*/D0 generator information | 7 | not applicable |
| cmsRun exit status | 0 | 0 |

These are interface/fit smoke tests, not signal-efficiency or fit-efficiency
measurements. Final-row counts need not equal the number of input triplets.

Important MC input contract: the merged stream stores `prunedGenParticles` and
`packedGenParticles`, not the old full `genParticles` collection. The local smoke
wrapper set `process.globalCorD0.genParticles = cms.InputTag('prunedGenParticles')`
on MC. Future MC ntuple campaign configs consuming this stream need the same
input adaptation; otherwise this older ntuplizer's optional generator tree
information would not be populated. The pruned collection retains D* decay trees.

Smoke configs, outputs and ROOT checks are under
`/work/submit/emanca/DstAlcaIntegration/validation/{mc_ntuple,data_ntuple}`;
the shared wrapper is `validation/cvh_smoke_cfg.py`. The optional additional
cascade ROOT file is produced by the existing diagnostic mode, not by an
ALCARECO event-content change. No CRAB campaign or PR was opened.

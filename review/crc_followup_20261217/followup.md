# CRC bug verification and RTL follow-up

This follow-up verifies the three separately submitted fixes and addresses the mechanical RTL findings from the APB4 review. The engineer disposition fields remain pending. [Bug report](../../verification/sim/verilator_crc/docs/bug_report.md) · [Original review](../crc_latest_rules_20261217/compliance_review.md)

## Fix verification

| Bug | Checks on the current design | Observed result |
|---|---|---|
| BUG-001 | Inspect the bit-mask and constant-product checks, compare divisibility for 7,967 data/chunk pairs, and check the byte-offset mask for 257 values. Run the rule checker and legal/illegal elaboration matrix. | ARI-05 clear. Mask and divisibility predicates agree. All five selectors elaborate and 21 invalid cases are rejected. |
| BUG-002 | Inspect the result-valid update in each of the five leaves. Check set/clear priority and rerun CRC, reset, output stall and result acceptance tests. | COM-13 clear. Each valid register has one reset/set/clear process with set before clear. |
| BUG-003 | Inspect the structural legacy checker and its selected leaf plus compare instance. Run the rule checker and elaborate all five selectors. | The legacy wrapper contains no procedural logic and has no HIE-02 finding. All five hierarchy checks pass. |

[Direct fix checks](bug_spot_checks.txt) · [Legacy static result](../../verification/sim/verilator_crc/runs/20261216T204355.142118Z/static/results.json) · [Legacy rule output](../../verification/sim/verilator_crc/runs/20261216T204355.142118Z/static/rules.log)

## Improvements

- The APB BUS control uses explicit priority selections, one-bit value operators, dedicated sequential signals and documented port groups. Software offsets, reset values and APB4/DMA signal behavior retain the approved contract. [BUS RTL](../../rtl/m_crc_apb4_bus.sv)
- The CORE adapter uses an explicit job-state enum with separate next-state, current-state and command/result processes. The method-4 functions take all dynamic inputs as arguments. [CORE RTL](../../rtl/m_crc_apb4_core.sv) · [Method 4 RTL](../../rtl/m_crc_parallel_full.sv)
- The version word comes from one `m_vlsit_tie` instance with the existing `0x00010001` value. The APB filelist includes the shared tie wrapper. The APB register bank remains handwritten. [APB top](../../rtl/m_crc_apb4.sv) · [Filelist](../../rtl/filelist_apb4.f)
- The same installed checker moved from 126 errors immediately after the three user fixes to **0 errors and 1 warning** after this follow-up. The remaining HIE-02 diagnostic is on `m_crc_apb4_core`, the functional child containing both job state and a datapath instance. The nine-file legacy source set reports **0 errors and 0 warnings**. [Current RTL rule check](rtl_rules.md)

## Functional and build evidence

| Check | Result | Evidence |
|---|---|---|
| Legacy Verilator regression | 114/114 full-regression runs pass across five methods and 33 configurations. All four injected faults are detected. All 28 supplemental reset runs pass. The disk budget guard stopped the first campaign after 108 passes. The final six runs used the same source snapshot in a second campaign. | [Base](../../verification/sim/verilator_crc/runs/20261216T204355.142118Z/results.json) · [Continuation](../../verification/sim/verilator_crc/runs/20261216T205148.124453Z/results.json) · [Base resets](../../verification/sim/verilator_crc/runs/20261216T204355.142118Z/reset_extension/results.json) · [Continuation resets](../../verification/sim/verilator_crc/runs/20261216T205148.124453Z/reset_extension/results.json) |
| APB4/CDC Verilator regression | 96/96 group results pass across 24 runs. The four groups cover the register contract, CRC profiles, long DMA transfer and CDC/IRQ/reset. The runner uses the synthesis cell view and metastability seeds 1, 19 and 97 at FIFO depths 2, 16 and 1024 with both clock-rate directions. | [Run](../../verification/crc_apb4/runs/20261216T204355.108351Z/results.json) |
| Legacy hierarchy, lint and negative elaboration | Five correct selector hierarchies, Verilator lint clean and all 21 negative parameter cases rejected. | [Static results](../../verification/sim/verilator_crc/runs/20261216T204355.142118Z/static/results.json) |
| Parameter-elaboration load-path checks | Zero findings on the new APB4 synthesis view and on both method-4 software-enable settings. | [APB4](apb_elab.txt) · [Method 4](m4_elab.txt) |
| APB4 Verilator strict lint | Default lint passes. `--Wall` reports 20 warnings on the simulation view and 4 on the synthesis view, chiefly in shared reset and synchronizer code. The remaining interface warnings cover unused `PPROT` and upper payload bits. | [Simulation](apb_strict_lint.txt) · [Synthesis](apb_synth_strict_lint.txt) |

### Legacy coverage on the current RTL

All 739 catalogued functional bins have hits. The bin identities match the previous catalog. The report aggregates 142 passing databases and uses zero exclusions. [Coverage report](../../verification/sim/verilator_crc/runs/20261216T204355.142118Z/coverage_final/report.md) · [Uncovered points](../../verification/sim/verilator_crc/runs/20261216T204355.142118Z/coverage_final/uncovered.json)

| Raw Verilator metric | Hit / measured | Coverage |
|---|---:|---:|
| Line | 473 / 492 | 96.14% |
| Branch | 657 / 754 | 87.14% |
| Expression | 683 / 739 | 92.42% |
| Toggle | 24,708 / 26,202 | 94.30% |
| FSM | 0 measured points | |

The raw coverage target remains open. The current database includes method-4 software configuration points that are constant in the legacy top. The job-start branch requires `PARA_SW_CFG != 0`, while legacy method 4 uses `PARA_SW_CFG=0`. The APB4 regression exercises the software path in its own top. Any coverage exclusion would need a reachability audit of the current database.

## Compliance still open

The previously identified generated-CSR integration, APB4 HDS and module documents, timing budgets, and physical clock/reset-domain analysis remain open. The installed R-034 evidence checker recognizes six synthesis runs and all three model seeds. It fails the assertion qualification because the logs lack the per-property exercise summary required by R-025. [R-034 check](apb_cdc_evidence.txt)

Reproduce from `004_CRC` using the same toolchain.

```powershell
python verification/crc_apb4/run_apb4.py --cdc-matrix
Push-Location verification/sim/verilator_crc
python scripts/run_crc.py --tier full
# Use the path printed by the full regression runner.
$campaign = 'runs/20261216T204355.142118Z'
python scripts/crc_static.py $campaign --rule-checker $env:VLSIT_RTL_RULE_CHECKER
python scripts/crc_reset_extension.py $campaign
python scripts/crc_coverage.py $campaign
Pop-Location
```

The retained run used `python scripts/run_crc.py --config M3W3D24 M2W16D8 --tier full` for the six remaining runs. Reproduce the retained merged report by applying `crc_reset_extension.py` to both campaigns, then passing the continuation through `crc_coverage.py $campaign --supplement $continuation`.

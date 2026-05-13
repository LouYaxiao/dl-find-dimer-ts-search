# MANIFEST

This file records the role and status of the files included in this cleaned package.

## Core Fortran modifications

|File|Role|Status|
|-|-|-|
|`modified-src/dlf\\\_dimer.f90`|Modified Dimer implementation with experimental LOR branch|keep / experimental|
|`modified-src/dlf\\\_lor\\\_state.f90`|LOR history-vector state and local subspace utilities|keep|
|`modified-src/dlf\\\_phase\\\_flag.f90`|Exposes rotation / translation phase flag to Python via C binding|keep|
|`modified-src/api.f90`|libdlfind API / callback interface file used during experiments|keep with cleanup notes|
|`modified-src/dl-find.f90`|Uploaded top-level flow-control file|keep as reference|
|`modified-src/CMakeLists.txt`|Source list for modified build; patched to include `dlf\\\_lor\\\_state.f90`|keep|
|`modified-src/CMakeLists.original.txt`|Original uploaded CMake source list before packaging edit|archive/reference|

## Python experiment scripts

|File|Role|Status|
|-|-|-|
|`experiments/mb25/run\\\_mb25\\\_basic.py`|Basic MB-25-style Dimer / LOR runner|keep|
|`experiments/mb25/run\\\_mb25\\\_with\\\_breakdown.py`|Cleaned runner with `DLFIND\\\_DLL\\\_PATH` environment-variable DLL path|recommended main runner|
|`experiments/mb25/run\\\_mb25\\\_with\\\_breakdown.original.py`|Original uploaded v2 runner with hard-coded local DLL path|archive/reference|
|`archive/prototypes/benchmark\\\_runner.py`|Early prototype using mock potential / simulated mode|archive only|

## Results

|File|Role|Status|
|-|-|-|
|`results/tables/toy\\\_main\\\_table\\\_R1\\\_R25.csv`|Cleaned MB-25-style main result table|main result|
|`results/tables/toy\\\_step\\\_breakdown\\\_v3.csv`|Rotation / translation ForceCalls breakdown table|main result|
|`archive/results/baker\\\_R1\\\_R25\\\_dimer\\\_lor\\\_results\\\*.csv`|Historical intermediate outputs|archive only|


| File | Role | Status |
|---|---|---|
| `results/tables/full_mb25_run/toy_main_table_R1_R25_reproduced.csv` | Full R1–R25 reproduced main result table | confirmed full-run output |
| `results/tables/full_mb25_run/toy_step_breakdown_reproduced.csv` | Full R1–R25 reproduced breakdown table | phase currently unclassified |
| `results/tables/full_mb25_run/toy_forcecalls_summary_reproduced.csv` | Full reproduced ForceCalls summary and speedup table | confirmed full-run output |
| `results/tables/full_mb25_run/full_run_summary.csv` | One-row summary of full run | confirmed full-run output |

## Inputs

| Path | Role | Status |
|---|---|---|
| `experiments/mb25/inputs/R1_start_geom.xyz`–`R25_start_geom.xyz` | Input geometries for the MB-25 toy-PES benchmark | required for full reproduction |

## Logs and reference docs

|Path|Role|Status|
|-|-|-|
|`archive/logs/\\\*.docx`|Original run-output documents|archive only|
|`archive/reference-docs/\\\*.pdf`|Previously written guides / debugging notes|archive/reference|




# MANIFEST

This file records the role and status of the files included in this cleaned package.

## Core Fortran modifications

| File | Role | Status |
|---|---|---|
| `modified-src/dlf_dimer.f90` | Modified Dimer implementation with experimental LOR branch | keep / experimental |
| `modified-src/dlf_lor_state.f90` | LOR history-vector state and local subspace utilities | keep |
| `modified-src/dlf_phase_flag.f90` | Exposes rotation / translation phase flag to Python via C binding | keep |
| `modified-src/api.f90` | libdlfind API / callback interface file used during experiments | keep with cleanup notes |
| `modified-src/dl-find.f90` | Uploaded top-level flow-control file | keep as reference |
| `modified-src/CMakeLists.txt` | Source list for modified build; patched to include `dlf_lor_state.f90` | keep |
| `modified-src/CMakeLists.original.txt` | Original uploaded CMake source list before packaging edit | archive/reference |

## Python experiment scripts

| File | Role | Status |
|---|---|---|
| `experiments/mb25/run_mb25_basic.py` | Basic MB-25-style Dimer / LOR runner | keep |
| `experiments/mb25/run_mb25_with_breakdown.py` | Cleaned runner with `DLFIND_DLL_PATH` environment-variable DLL path | recommended main runner |
| `experiments/mb25/run_mb25_with_breakdown.original.py` | Original uploaded v2 runner with hard-coded local DLL path | archive/reference |
| `archive/prototypes/benchmark_runner.py` | Early prototype using mock potential / simulated mode | archive only |

## Results

| File | Role | Status |
|---|---|---|
| `results/tables/toy_main_table_R1_R25.csv` | Cleaned MB-25-style main result table | main result |
| `results/tables/toy_step_breakdown_v3.csv` | Rotation / translation ForceCalls breakdown table | main result |
| `archive/results/baker_R1_R25_dimer_lor_results*.csv` | Historical intermediate outputs | archive only |

## Logs and reference docs

| Path | Role | Status |
|---|---|---|
| `archive/logs/*.docx` | Original run-output documents | archive only |
| `archive/reference-docs/*.pdf` | Previously written guides / debugging notes | archive/reference |

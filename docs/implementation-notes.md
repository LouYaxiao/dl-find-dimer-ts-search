# Implementation Notes

## Experimental LOR entry point

In this modified build, `iopt=20` is used as the entry point for the experimental LOR-Dimer branch. This is a build-specific convention and should not be interpreted as the upstream DL-FIND default meaning of `iopt=20`.

## Core source changes

- `dlf_dimer.f90` contains the experimental Dimer / LOR-Dimer control logic.
- `dlf_lor_state.f90` stores LOR history-vector information and local subspace state.
- `dlf_phase_flag.f90` exposes an integer phase flag for Python-side callback counting.
- `api.f90` is preserved because the Python/Fortran callback interface was part of the experimental workflow.

## Phase breakdown idea

The runner `experiments/mb25/run_mb25_with_breakdown.py` calls `get_dlf_phase_flag()` from the rebuilt DLL and uses the value to split energy/gradient callback counts into rotation and translation phases.

# modified-src

This directory contains experimental Fortran source files used in the thesis experiments.

These files should be treated as a modified DL-FIND experimental build, not as an official upstream DL-FIND release.

## Key files

- `dlf_dimer.f90`: modified Dimer implementation with the experimental LOR branch.
- `dlf_lor_state.f90`: LOR history-vector and local subspace state module.
- `dlf_phase_flag.f90`: small helper module exposing rotation/translation phase information to Python.
- `api.f90`: libdlfind callback/API interface file used in the experiments.
- `CMakeLists.txt`: source list patched to include `dlf_lor_state.f90` and `dlf_phase_flag.f90` before `dlf_dimer.f90`.

## Build note

If you apply these files to an upstream DL-FIND/libdlfind checkout, check module ordering carefully. `dlf_lor_state.f90` and `dlf_phase_flag.f90` must be compiled before `dlf_dimer.f90`.

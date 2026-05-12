# Result Semantics

## What does R1–R25 mean here?

The labels `R1`–`R25` follow a Baker-style indexing convention. In this cleaned package, however, the main reproducible benchmark uses the Müller–Brown toy potential.

Coordinates are read from `R*_start_geom.xyz`, but selected coordinate dimensions are projected onto the two-dimensional Müller–Brown surface. These results should therefore be interpreted as a controlled toy-PES / MB-25 benchmark, not as a full chemical reproduction of the original Baker molecular reaction benchmark.

## What is ForceCalls?

`ForceCalls` counts the number of times the energy/gradient callback is called by DL-FIND.

For expensive electronic-structure calculations, callback count is often a more stable algorithmic cost metric than wall-clock time.

## What are RotationCalls and TranslationCalls?

In the modified Fortran build, `dlf_phase_flag.f90` exposes a phase flag. The Python runner reads this flag during each callback and accumulates calls by phase:

- `RotationCalls`: calls during Dimer rotation;
- `TranslationCalls`: calls during translation / midpoint update;
- `ForceCalls`: total callback count.

If the phase flag is not active or not correctly bound to the rebuilt DLL, phase-specific counts may be missing or misleading.

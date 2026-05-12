# DL-FIND Dimer / LOR-Dimer Toy Benchmark Experiments

This repository is a cleaned research-code package for thesis experiments based on DL-FIND. It collects experimental Fortran source modifications, Python drivers, toy benchmark result tables, plotting scripts, and reproducibility notes.

> This is **not** an official DL-FIND distribution. It is an experimental research repository built around a modified DL-FIND/libdlfind workflow.

## Project scope

The main reproducible benchmark here is a Müller–Brown toy potential benchmark organized with Baker-style `R1`–`R25` labels. In the scripts, coordinates are read from `R*_start_geom.xyz`, but selected coordinate dimensions are projected onto the two-dimensional Müller–Brown potential. Therefore, the included tables should be interpreted as a controlled toy-PES / MB-25 benchmark, not as a full chemical reproduction of the original Baker molecular reaction set.

## What is included

- `modified-src/`: experimental DL-FIND Fortran source files used for Dimer / LOR-Dimer testing.
- `experiments/mb25/`: Python runners for the Müller–Brown / MB-25-style toy benchmark.
- `results/tables/`: cleaned result tables for the toy benchmark.
- `scripts/`: analysis and plotting scripts.
- `docs/`: build notes, implementation notes, result semantics, and limitations.
- `archive/`: historical prototypes, intermediate outputs, logs, and reference notes.

## Experimental method mapping

In this experimental build:

- `iopt=1` is used for the baseline Dimer branch.
- `iopt=20` is used as an entry point for the experimental LOR-Dimer branch.

The `iopt=20` meaning applies only to this modified build and should not be assumed to match upstream DL-FIND defaults.

## Quick start

The runnable scripts require a locally built `libdlfind` and a compatible Python environment.

For the phase-breakdown runner, set the DLL path first on Windows:

```bat
set DLFIND_DLL_PATH=D:\Anaconda\envs\dlfind-test\Lib\site-packages\libdlfind\libdlfind.dll
```

Then run:

```bash
python experiments/mb25/run_mb25_with_breakdown.py
```

To regenerate the example rotation/translation plot from the included table:

```bash
python scripts/plot_toy_step_breakdown.py   --input results/tables/toy_step_breakdown_v3.csv   --output results/figures/toy
```

## Important notes

1. The Fortran files are experimental modifications, not a polished upstream patch.
2. `modified-src/CMakeLists.txt` has been adjusted to include `dlf_lor_state.f90` before `dlf_dimer.f90`.
3. Some archived files keep older names such as `baker_R1_R25...`; these are historical outputs and should not be used as the authoritative cleaned result tables.
4. The original thesis PDF is intentionally not included in this package to avoid publishing personal or review-related material.

## Recommended citation wording

If you reference this repository, describe it as:

> Experimental research code and reproducibility materials for Dimer-type transition-state search tests based on DL-FIND, including a Müller–Brown MB-25 toy benchmark and an experimental LOR-Dimer branch.

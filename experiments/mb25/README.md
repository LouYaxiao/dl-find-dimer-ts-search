# MB-25 toy benchmark runners

This directory contains Python runners for the Müller–Brown toy potential benchmark organized with Baker-style `R1`–`R25` labels.

## Main scripts

- `run_mb25_basic.py`: basic runner.
- `run_mb25_with_breakdown.py`: recommended runner with ForceCalls and rotation/translation phase breakdown.
- `run_mb25_with_breakdown.original.py`: original uploaded script preserved for reference.

## Inputs

The scripts expect files such as `R1_start_geom.xyz`, `R2_start_geom.xyz`, ... in this directory or in the same directory as the runner. The uploaded package did not include those `.xyz` inputs, so `inputs/` currently contains only a placeholder.

## Windows DLL path

For `run_mb25_with_breakdown.py`, set:

```bat
set DLFIND_DLL_PATH=path\to\libdlfind.dll
```

before running the script.

# Full MB-25 Toy-PES ForceCalls Reproduction

This document records the confirmed full MB-25 toy-PES ForceCalls reproduction checkpoint.

## Scope

The labels `R1`–`R25` follow a Baker-style indexing convention. In this repository, however, the actual energy and gradient callback uses the Müller–Brown toy potential projected onto coordinate dimensions `(0, 1)`.

This checkpoint confirms total `ForceCalls` reproduction for the MB-25 toy-PES benchmark. It does not yet confirm rotation/translation phase-level decomposition.

## Environment

Activate the conda environment:

```cmd
conda activate dlfind-test

Check Python:

python -c "import sys; print(sys.executable)"

Check libdlfind.callback:

python -c "import libdlfind.callback; print('callback ok')"

If ModuleNotFoundError: No module named 'libdlfind.callback' appears, the wrong Python interpreter is being used or the conda environment is not activated.

Input Files

The full run requires:

experiments/mb25/inputs/R1_start_geom.xyz
experiments/mb25/inputs/R2_start_geom.xyz
...
experiments/mb25/inputs/R25_start_geom.xyz
Full Run Command
python experiments\mb25\run_mb25_with_breakdown.py --cases all --methods dimer,lor --output-dir results\tables\full_mb25_run
Output Files
results/tables/full_mb25_run/toy_main_table_R1_R25_reproduced.csv
results/tables/full_mb25_run/toy_step_breakdown_reproduced.csv
results/tables/full_mb25_run/toy_forcecalls_summary_reproduced.csv
results/tables/full_mb25_run/full_run_summary.csv
Confirmed Result
25 Dimer runs
25 LOR runs
50 total result rows
mean speedup = 3.4780

The full-run summary is stored in:

results/tables/full_mb25_run/full_run_summary.csv

The ForceCalls comparison table is stored in:

results/tables/full_mb25_run/toy_forcecalls_summary_reproduced.csv
Interpretation

ForceCalls counts the number of times DL-FIND calls the Python energy/gradient callback. For expensive potential evaluations, this is a more stable algorithmic cost metric than wall-clock time.

The reproduced mean speedup is computed as:

Dimer ForceCalls / LOR ForceCalls
Current Limitation

RotationCalls and TranslationCalls are not yet classified in this run. All calls are currently reported as UnclassifiedCalls.

Therefore, this checkpoint confirms total ForceCalls reproduction, not rotation/translation phase-level decomposition.


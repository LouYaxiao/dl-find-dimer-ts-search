# DL-FIND Dimer / LOR-Dimer Toy-PES Experiments

This repository organizes thesis-related research code and reproducibility materials for Dimer-type transition-state search experiments based on DL-FIND.

本仓库整理了基于 DL-FIND 的 Dimer / LOR-Dimer 过渡态搜索实验代码、修改文件与复现材料。当前版本主要支持 Müller–Brown toy PES 上的 MB-25 ForceCalls 复现实验，并保留了 Fortran 修改、Python 调用脚本、结果表与工程说明。

> This is not an official DL-FIND distribution.  
> 本仓库不是 DL-FIND 的官方发行版本，而是基于 DL-FIND 的实验构建与论文代码整理。

---

## Project Scope

This project focuses on:

- modified DL-FIND Fortran source files for experimental Dimer / LOR-Dimer behavior;
- Python runners for calling `libdlfind` through callback-based energy / gradient evaluation;
- Müller–Brown toy-PES experiments with Baker-style `R1`–`R25` indexing;
- ForceCalls counting for Dimer / LOR comparison;
- reproducibility notes for rebuilding, rerunning, and interpreting the experiments.

The main confirmed result is a full MB-25 toy-PES ForceCalls reproduction:

```text
25 Dimer runs
25 LOR runs
50 total result rows
mean speedup = 3.4780
Important Note on R1–R25

The labels R1–R25 follow a Baker-style indexing convention. However, the current reproducible benchmark in this repository uses a Müller–Brown toy potential projected onto selected coordinate dimensions.

Therefore, the current R1–R25 results should be interpreted as:

MB-25 toy-PES benchmark cases with Baker-style labels,

not as a full reproduction of the original Baker molecular reaction benchmark.

中文说明：

本仓库中的 R1–R25 主要沿用 Baker 风格编号，但当前可复现实验使用的是 Müller–Brown 玩具势能面。它们应理解为受控 toy-PES 数值测试，而不是原始 Baker 分子反应基准的完整化学复现。

Repository Structure
.
├── README.md
├── MANIFEST.md
├── modified-src/
│   ├── api.f90
│   ├── dlf_dimer.f90
│   ├── dlf_lor_state.f90
│   ├── dlf_phase_flag.f90
│   └── CMakeLists.txt
├── experiments/
│   └── mb25/
│       ├── run_mb25_with_breakdown.py
│       └── inputs/
│           ├── R1_start_geom.xyz
│           └── ...
├── results/
│   └── tables/
│       └── full_mb25_run/
├── scripts/
│   └── plot_toy_step_breakdown.py
├── docs/
└── archive/
Environment

The original local test environment used:

conda environment: dlfind-test
Python package: libdlfind
DLL: libdlfind.dll

Activate the environment:

conda activate dlfind-test

Check Python:

python -c "import sys; print(sys.executable)"

Check libdlfind:

python -c "import libdlfind; print(libdlfind.__file__)"

Check callback support:

python -c "import libdlfind.callback; print('callback ok')"

If ModuleNotFoundError: No module named 'libdlfind.callback' appears, the environment is not activated correctly or the wrong Python interpreter is being used.

DLL Setup on Windows

If needed, set the DLL path manually:

set DLFIND_DLL_PATH=D:\Anaconda\envs\dlfind-test\Lib\site-packages\libdlfind\libdlfind.dll

The runner will also try to locate libdlfind.dll automatically from the installed libdlfind package directory.

On Windows / Python 3.8+, DLL dependency loading may require the DLL directory to be added explicitly. The runner handles this through os.add_dll_directory().

Quick Start

Show help:

python experiments\mb25\run_mb25_with_breakdown.py --help

Run the minimal R1 Dimer demo:

python experiments\mb25\run_mb25_with_breakdown.py --cases R1 --methods dimer

Run R1 with both Dimer and LOR:

python experiments\mb25\run_mb25_with_breakdown.py --cases R1 --methods dimer,lor

Run selected cases:

python experiments\mb25\run_mb25_with_breakdown.py --cases R1,R9,R25 --methods dimer,lor

Run the full R1–R25 toy-PES benchmark:

python experiments\mb25\run_mb25_with_breakdown.py --cases all --methods dimer,lor --output-dir results\tables\full_mb25_run
Confirmed Reproducibility Status

The current confirmed reproducibility level is:

Level 5: Reproduce all R1–R25 toy-PES ForceCalls results.

Confirmed full-run output:

25 Dimer runs
25 LOR runs
50 total result rows
mean speedup = 3.4780

The reproduced full-run tables are stored in:

results/tables/full_mb25_run/

For detailed instructions, see:

docs/full-mb25-reproduction.md
Output Files

The standardized runner writes reproduced result tables to the selected output directory.

For the confirmed full run:

results/tables/full_mb25_run/toy_main_table_R1_R25_reproduced.csv
results/tables/full_mb25_run/toy_step_breakdown_reproduced.csv
results/tables/full_mb25_run/toy_forcecalls_summary_reproduced.csv
results/tables/full_mb25_run/full_run_summary.csv

Main result columns include:

Reaction
Method
ForceCalls
Steps
FinalEnergy
Status
Time
MaxCycle
MaxForceCalls
MB_DIMS
Natoms

Breakdown columns include:

Reaction
Method
ForceCalls
RotationCalls
TranslationCalls
UnclassifiedCalls
Status
Plotting Existing Results

To reproduce the toy step-breakdown figure from an existing CSV table:

python scripts\plot_toy_step_breakdown.py --input results\tables\toy_step_breakdown_v3.csv --output results\figures\toy

To plot newly reproduced results:

python scripts\plot_toy_step_breakdown.py --input results\tables\full_mb25_run\toy_step_breakdown_reproduced.csv --output results\figures\toy
Modified DL-FIND Source Files

The directory modified-src/ contains selected Fortran source files used in the experimental build:

api.f90
dlf_dimer.f90
dlf_lor_state.f90
dlf_phase_flag.f90
CMakeLists.txt

These files are provided for inspection and reproducibility. They are not intended to replace the official DL-FIND distribution directly.

In this experimental build, iopt=20 is used as an entry point for the LOR-style branch. This meaning is specific to this repository and should not be interpreted as the default upstream DL-FIND semantics.

Known Limitations

Current limitations:

The current benchmark uses a Müller–Brown toy potential, not the original Baker molecular PES.
Phase breakdown is not yet reproduced: RotationCalls and TranslationCalls are currently reported as zero, while all calls are classified as UnclassifiedCalls.
The current full-run checkpoint confirms total ForceCalls reproduction, not phase-level decomposition.
The Fortran source files are experimental thesis-build files and may contain implementation-specific assumptions.
This repository is for research documentation and reproducibility, not for production use.
Reproducibility Levels

This repository is organized around layered reproducibility:

Level 1: Read project structure and result semantics.
Level 2: Run the minimal R1 Dimer demo.
Level 3: Run R1 Dimer + LOR.
Level 4: Run selected cases such as R1, R9, R25.
Level 5: Reproduce all R1–R25 toy-PES ForceCalls results.
Level 6: Rebuild the modified DL-FIND experimental DLL from source.

Current confirmed level:

Level 5: Reproduce all R1–R25 toy-PES ForceCalls results.
Citation and Acknowledgement

This project is based on experiments built around DL-FIND. Please cite the original DL-FIND work when using DL-FIND-related results.

This repository is part of a thesis-related research-code organization effort and is maintained as a reproducible record of the experimental workflow.
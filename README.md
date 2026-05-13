# DL-FIND Dimer / LOR-Dimer Toy-PES Experiments

This repository organizes thesis-related research code and reproducibility materials for Dimer-type transition-state search experiments based on DL-FIND.

本仓库整理了基于 DL-FIND 的 Dimer / LOR-Dimer 过渡态搜索实验代码、修改文件与复现材料。当前版本主要支持 Müller–Brown toy PES 上的最小复现实验，并保留了 Fortran 修改、Python 调用脚本、结果表与工程说明。

> This is not an official DL-FIND distribution.  
> 本仓库不是 DL-FIND 的官方发行版本，而是基于 DL-FIND 的实验构建与论文代码整理。

---

## Project Scope

This project focuses on:

- modified DL-FIND Fortran source files for experimental Dimer / LOR-Dimer behavior;
- Python runners for calling `libdlfind` through callback-based energy / gradient evaluation;
- Müller–Brown toy-PES experiments with Baker-style R1–R25 indexing;
- ForceCalls counting and partial rotation / translation breakdown;
- reproducibility notes for rebuilding, rerunning, and interpreting the experiments.

当前仓库的主线是：

> 使用 DL-FIND 调用框架，在 Müller–Brown 玩具势能面上复现 Dimer / LOR-Dimer 相关实验流程。

---

## Important Note on R1–R25

The labels `R1`–`R25` follow a Baker-style indexing convention.  
However, the current reproducible benchmark in this repository uses a Müller–Brown toy potential projected onto selected coordinate dimensions.

Therefore, the current `R1`–`R25` results should be interpreted as:

> MB-25 toy-PES benchmark cases with Baker-style labels,

not as a full reproduction of the original Baker molecular reaction benchmark.

中文说明：

本仓库中的 `R1`–`R25` 主要沿用 Baker 风格编号，但当前可复现实验使用的是 Müller–Brown 玩具势能面。它们应理解为受控 toy-PES 数值测试，而不是原始 Baker 分子反应基准的完整化学复现。

---

## Repository Structure

```text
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
│           └── R1_start_geom.xyz
├── results/
│   └── tables/
│       ├── toy_main_table_R1_R25.csv
│       ├── toy_step_breakdown_v3.csv
│       ├── toy_main_table_R1_R25_reproduced.csv
│       └── toy_step_breakdown_reproduced.csv
├── scripts/
│   └── plot_toy_step_breakdown.py
├── docs/
└── archive/
Current Reproducible Status

At the current stage, the repository supports a minimal reproducible demo:

python experiments\mb25\run_mb25_with_breakdown.py --cases R1 --methods dimer

This demo has been tested in the dlfind-test conda environment and produces:

results\tables\toy_main_table_R1_R25_reproduced.csv
results\tables\toy_step_breakdown_reproduced.csv

The current minimal demo confirms that:

the Python runner can import libdlfind;
libdlfind.dll can be loaded;
R1_start_geom.xyz can be read;
DL-FIND can run through the callback interface;
ForceCalls can be counted;
results can be exported as CSV files.
Environment

The original local test environment used:

conda environment: dlfind-test
Python package: libdlfind
DLL: libdlfind.dll

To activate the environment:

conda activate dlfind-test

Check Python:

python -c "import sys; print(sys.executable)"

Check libdlfind:

python -c "import libdlfind; print(libdlfind.__file__)"

Check callback support:

python -c "import libdlfind.callback; print('callback ok')"
DLL Setup on Windows

If needed, set the DLL path manually:

set DLFIND_DLL_PATH=D:\Anaconda\envs\dlfind-test\Lib\site-packages\libdlfind\libdlfind.dll

The runner will also try to locate libdlfind.dll automatically from the installed libdlfind package directory.

On Windows / Python 3.8+, DLL dependency loading may require the DLL directory to be added explicitly. The runner handles this through os.add_dll_directory().

## Before Running

Please make sure the correct conda environment is activated:

```cmd
conda activate dlfind-test

Check that the Python executable points to the intended environment:

python -c "import sys; print(sys.executable)"

It should look like:

D:\Anaconda\envs\dlfind-test\python.exe

Then check libdlfind.callback:

python -c "import libdlfind.callback; print('callback ok')"

If ModuleNotFoundError: No module named 'libdlfind.callback' appears, the environment is not activated correctly or the wrong Python interpreter is being used.


然后提交：

```cmd
git add README.md
git commit -m "Document conda environment activation requirement"
2. 记录当前 R1 对照结果

建议新建一个小文档：

notepad docs\r1-demo-result.md

写入：

# R1 Minimal Demo Result

This document records the first confirmed reproducible demo in this repository.

## Command

```cmd
conda activate dlfind-test
python experiments\mb25\run_mb25_with_breakdown.py --cases R1 --methods dimer,lor
Result
Reaction	Method	ForceCalls	Steps	FinalEnergy	Status
R1	Dimer	39	39	-108.16672411665621	Finished
R1	LOR	11	11	-80.76781812965706	Finished
Notes
This result uses the Müller–Brown toy PES projected onto coordinate dimensions (0, 1).
The R1 label follows the Baker-style indexing convention used in the MB-25 toy benchmark.
RotationCalls and TranslationCalls are currently reported as zero, while all calls are classified as UnclassifiedCalls. Therefore, this checkpoint confirms total ForceCalls reproduction, not phase-level breakdown reproduction.
In this experimental build, iopt=20 is used as the LOR-style branch entry point.

提交：

```cmd
git add docs\r1-demo-result.md
git commit -m "Add R1 minimal demo result note"

Quick Start
1. Run help
python experiments\mb25\run_mb25_with_breakdown.py --help
2. Run the minimal R1 Dimer demo
python experiments\mb25\run_mb25_with_breakdown.py --cases R1 --methods dimer
3. Run R1 with both Dimer and LOR
python experiments\mb25\run_mb25_with_breakdown.py --cases R1 --methods dimer,lor
4. Run selected cases
python experiments\mb25\run_mb25_with_breakdown.py --cases R1,R9,R25 --methods dimer,lor
5. Run all R1–R25 cases
python experiments\mb25\run_mb25_with_breakdown.py --cases all --methods dimer,lor

Full R1–R25 reproduction requires all corresponding input files:

experiments/mb25/inputs/R1_start_geom.xyz
experiments/mb25/inputs/R2_start_geom.xyz
...
experiments/mb25/inputs/R25_start_geom.xyz

At the current stage, only the minimal R1 input is confirmed.

Output Files

The standardized runner writes reproduced result tables to:

results/tables/toy_main_table_R1_R25_reproduced.csv
results/tables/toy_step_breakdown_reproduced.csv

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

Note: If RotationCalls and TranslationCalls are zero while UnclassifiedCalls equals ForceCalls, this means that the phase flag was not classified into rotation or translation during that run. The run may still be valid for total ForceCalls, but not for phase breakdown analysis.

Plotting Existing Results

To reproduce the toy step-breakdown figure from an existing CSV table:

python scripts\plot_toy_step_breakdown.py --input results\tables\toy_step_breakdown_v3.csv --output results\figures\toy

To plot newly reproduced results:

python scripts\plot_toy_step_breakdown.py --input results\tables\toy_step_breakdown_reproduced.csv --output results\figures\toy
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

The repository currently confirms the minimal R1 + Dimer demo.
Full R1–R25 reproduction requires additional R*_start_geom.xyz input files.
The current benchmark uses a Müller–Brown toy potential, not the original Baker molecular PES.
Phase breakdown may be unavailable or reported as unclassified depending on the rebuilt DLL and Fortran phase-flag instrumentation.
The Fortran source files are experimental thesis-build files and may still contain implementation-specific assumptions.
This repository is for research documentation and reproducibility, not for production use.
Suggested Reproducibility Levels

This repository is organized around layered reproducibility:

Level 1: Read project structure and result semantics.
Level 2: Run the minimal R1 Dimer demo.
Level 3: Run R1 Dimer + LOR.
Level 4: Run selected cases such as R1, R9, R25.
Level 5: Reproduce all R1–R25 toy-PES results.
Level 6: Rebuild the modified DL-FIND experimental DLL from source.

The current confirmed level is:

Level 5: Reproduce all R1–R25 toy-PES results.


## Confirmed Full MB-25 Toy-PES Run

Command:

```cmd
python experiments\mb25\run_mb25_with_breakdown.py --cases all --methods dimer,lor --output-dir results\tables\full_mb25_run

Confirmed output:

25 Dimer runs
25 LOR runs
50 total result rows
mean speedup = 3.4780

The reproduced ForceCalls summary is stored in:

results/tables/full_mb25_run/toy_forcecalls_summary_reproduced.csv

Current limitation:

RotationCalls and TranslationCalls are not yet classified in this run;
all calls are currently reported as UnclassifiedCalls.

Citation and Acknowledgement

This project is based on experiments built around DL-FIND. Please cite the original DL-FIND work when using DL-FIND-related results.

This repository is part of a thesis-related research-code organization effort and is maintained as a reproducible record of the experimental workflow.
"""
Run MB-25 toy-PES Dimer / LOR-Dimer experiments with DL-FIND.

This script uses a Müller–Brown toy potential projected onto selected
coordinate dimensions. The labels R1–R25 follow a Baker-style indexing
convention, but these are toy-PES benchmark cases, not full Baker molecular
reaction calculations.

Examples
--------
Show help:

    python experiments/mb25/run_mb25_with_breakdown.py --help

Run a minimal Dimer demo:

    python experiments/mb25/run_mb25_with_breakdown.py --cases R1 --methods dimer

Run Dimer and LOR on R1:

    python experiments/mb25/run_mb25_with_breakdown.py --cases R1 --methods dimer,lor

Run representative cases:

    python experiments/mb25/run_mb25_with_breakdown.py --cases R1,R9,R25 --methods dimer,lor

Run all R1-R25 cases:

    python experiments/mb25/run_mb25_with_breakdown.py --cases all --methods dimer,lor

Optional DLL path:

    set DLFIND_DLL_PATH=D:\\Anaconda\\envs\\dlfind-test\\Lib\\site-packages\\libdlfind\\libdlfind.dll
"""

from __future__ import annotations

import argparse
import ctypes
import os
import time
from pathlib import Path

import numpy as np
import pandas as pd

try:
    import libdlfind
    from libdlfind.callback import (
        dlf_get_gradient_wrapper,
        dlf_put_coords_wrapper,
        make_dlf_get_params,
    )
except Exception as exc:
    raise RuntimeError(
        "Failed to import libdlfind. Please activate the environment that contains "
        "the rebuilt libdlfind package, for example: conda activate dlfind-test"
    ) from exc


# ============================================================
# Global counters
# ============================================================

force_calls = 0
rotation_calls = 0
translation_calls = 0
MAX_FORCE_CALLS = 5000
_phase_dll = None


# ============================================================
# Müller–Brown PES
# ============================================================

MB_DIMS = (0, 1)


def muller_brown_logic(x: float, y: float) -> tuple[float, float, float]:
    """Return Müller–Brown energy and gradient components."""
    A = np.array([-200, -100, -170, 15], dtype=float)
    a = np.array([-1, -1, -6.5, 0.7], dtype=float)
    b = np.array([0, 0, 11, 0.6], dtype=float)
    c = np.array([-10, -10, -6.5, 0.7], dtype=float)
    x0 = np.array([1, 0, -0.5, -1], dtype=float)
    y0 = np.array([0, 0.5, 1.5, 1], dtype=float)

    energy = 0.0
    gx = 0.0
    gy = 0.0

    for i in range(4):
        dx = x - x0[i]
        dy = y - y0[i]
        exp_term = np.exp(a[i] * dx * dx + b[i] * dx * dy + c[i] * dy * dy)
        term = A[i] * exp_term
        energy += term
        gx += term * (2 * a[i] * dx + b[i] * dy)
        gy += term * (b[i] * dx + 2 * c[i] * dy)

    return float(energy), float(gx), float(gy)


def compute_energy_and_gradient(coords_flat: np.ndarray) -> tuple[float, np.ndarray]:
    """
    Project selected coordinates onto the 2D Müller–Brown potential.

    Only coords_flat[MB_DIMS[0]] and coords_flat[MB_DIMS[1]] are used as x, y.
    All other gradient components are set to zero.
    """
    coords_flat = np.array(coords_flat, dtype=float)

    x = float(coords_flat[MB_DIMS[0]])
    y = float(coords_flat[MB_DIMS[1]])

    energy, gx, gy = muller_brown_logic(x, y)

    grad = np.zeros_like(coords_flat)
    grad[MB_DIMS[0]] = gx
    grad[MB_DIMS[1]] = gy

    return energy, grad


# ============================================================
# DLL / phase flag support
# ============================================================

def find_libdlfind_dll(dll_path_arg: str | None) -> str | None:
    """
    Find libdlfind.dll.

    Priority:
    1. --dll-path argument
    2. DLFIND_DLL_PATH environment variable
    3. installed libdlfind package directory
    """
    candidates = []

    if dll_path_arg:
        candidates.append(dll_path_arg)

    env_path = os.environ.get("DLFIND_DLL_PATH")
    if env_path:
        candidates.append(env_path)

    try:
        package_dir = list(libdlfind.__path__)[0]
        candidates.append(os.path.join(package_dir, "libdlfind.dll"))
    except Exception:
        pass

    for candidate in candidates:
        if candidate and os.path.exists(candidate):
            return candidate

    return None


def configure_phase_dll(dll_path_arg: str | None) -> None:
    """
    Configure DLL binding used to read the Fortran phase flag.

    If the DLL cannot be loaded, the script still runs, but rotation /
    translation breakdown will be reported as unclassified.
    """
    global _phase_dll

    dll_path = find_libdlfind_dll(dll_path_arg)

    if dll_path is None:
        print("[warning] libdlfind.dll not found. Phase breakdown disabled.")
        _phase_dll = None
        return

    dll_dir = os.path.dirname(dll_path)

    # Important on Windows / Python 3.8+:
    # Add DLL directory so dependencies such as libgfortran, libopenblas,
    # and libwinpthread can also be found.
    if hasattr(os, "add_dll_directory"):
        os.add_dll_directory(dll_dir)

    try:
        _phase_dll = ctypes.CDLL(dll_path)
        _phase_dll.get_dlf_phase_flag.restype = ctypes.c_int
        print(f"[info] Phase flag DLL loaded: {dll_path}")
    except Exception as exc:
        print(f"[warning] Failed to load phase flag DLL: {exc}")
        print("[warning] Phase breakdown disabled.")
        _phase_dll = None


def read_phase_flag() -> int:
    """Read current DL-FIND phase flag: 1=rotation, 2=translation, 0=unknown."""
    if _phase_dll is None:
        return 0

    try:
        return int(_phase_dll.get_dlf_phase_flag())
    except Exception:
        return 0


def reset_counters() -> None:
    global force_calls, rotation_calls, translation_calls
    force_calls = 0
    rotation_calls = 0
    translation_calls = 0


# ============================================================
# DL-FIND callbacks
# ============================================================

@dlf_get_gradient_wrapper
def e_g_func(coords: np.ndarray, iimage: int, kiter: int):
    global force_calls, rotation_calls, translation_calls

    force_calls += 1

    if force_calls > MAX_FORCE_CALLS:
        raise RuntimeError(f"Force call limit exceeded: {MAX_FORCE_CALLS}")

    phase = read_phase_flag()
    if phase == 1:
        rotation_calls += 1
    elif phase == 2:
        translation_calls += 1

    energy, gradient = compute_energy_and_gradient(coords.reshape(-1))
    return energy, gradient.reshape(coords.shape)


@dlf_put_coords_wrapper
def store_results(
    switch: int,
    energy: float,
    coords: np.ndarray,
    iam: int,
    traj_energies: list,
    traj_coords: list,
):
    traj_energies.append(float(energy))
    traj_coords.append(np.array(coords))
    return


# ============================================================
# I/O helpers
# ============================================================

def load_xyz_geom(tag: str, input_dir: Path) -> tuple[list[str], np.ndarray]:
    xyz_path = input_dir / f"{tag}_start_geom.xyz"

    if not xyz_path.exists():
        raise FileNotFoundError(f"Missing input geometry: {xyz_path}")

    text = xyz_path.read_text(encoding="utf-8", errors="ignore")
    lines = text.strip().splitlines()

    if not lines:
        raise ValueError(f"Empty xyz file: {xyz_path}")

    n_atoms = int(lines[0])

    symbols = []
    coords = []

    for line in lines[2:2 + n_atoms]:
        parts = line.split()
        if len(parts) < 4:
            raise ValueError(f"Invalid xyz line in {xyz_path}: {line}")
        symbols.append(parts[0])
        coords.append([float(parts[1]), float(parts[2]), float(parts[3])])

    coords_flat = np.array(coords, dtype=float).reshape(-1)
    return symbols, coords_flat


def parse_cases(cases_arg: str) -> list[str]:
    if cases_arg.lower() == "all":
        return [f"R{i}" for i in range(1, 26)]

    cases = []
    for item in cases_arg.split(","):
        item = item.strip()
        if not item:
            continue
        if item.upper().startswith("R"):
            cases.append(item.upper())
        else:
            cases.append(f"R{int(item)}")
    return cases


def parse_methods(methods_arg: str) -> list[str]:
    methods = [m.strip().lower() for m in methods_arg.split(",") if m.strip()]
    for method in methods:
        if method not in {"dimer", "lor"}:
            raise ValueError(f"Unknown method: {method}")
    return methods


def pick_maxcycle(tag: str) -> int:
    if tag == "R1":
        return 50
    if tag == "R9":
        return 500
    return 300


# ============================================================
# Benchmark logic
# ============================================================

def run_one_case(tag: str, method: str, input_dir: Path) -> tuple[dict, dict]:
    reset_counters()

    print(f"\n>>> Start case: {tag} | method: {method}")

    symbols, coords_flat = load_xyz_geom(tag, input_dir)
    nat = len(symbols)
    nvar = nat * 3

    print(f"    atoms: {nat}, variables: {nvar}")

    if method == "dimer":
        iopt = 1
    elif method == "lor":
        iopt = 20
    else:
        raise ValueError(f"Unknown method: {method}")

    coords_mat = coords_flat.reshape(nat, 3)
    maxcycle = pick_maxcycle(tag)

    dlf_get_params = make_dlf_get_params(
        coords=coords_mat,
        printl=1,
        icoord=0,
        iopt=iopt,
        inithessian=4,
        maxcycle=maxcycle,
    )

    traj_energies: list[float] = []
    traj_coords: list[np.ndarray] = []

    dlf_put_coords = lambda *args, **kwargs: store_results(
        *args,
        traj_energies=traj_energies,
        traj_coords=traj_coords,
    )

    status = "Unknown"
    t0 = time.time()

    try:
        libdlfind.dl_find(
            nvarin=nvar,
            dlf_get_gradient=e_g_func,
            dlf_get_params=dlf_get_params,
            dlf_put_coords=dlf_put_coords,
        )
        status = "Finished"
    except Exception as exc:
        print(f"    calculation failed: {exc}")
        status = "Failed"

    t1 = time.time()

    final_energy = traj_energies[-1] if traj_energies else np.nan
    n_steps = len(traj_energies)
    unclassified_calls = force_calls - rotation_calls - translation_calls

    method_label = "Dimer" if method == "dimer" else "LOR"

    main_row = {
        "Reaction": tag,
        "Method": method_label,
        "ForceCalls": force_calls,
        "Steps": n_steps,
        "FinalEnergy": final_energy,
        "Status": status,
        "Time": t1 - t0,
        "MaxCycle": maxcycle,
        "MaxForceCalls": MAX_FORCE_CALLS,
        "MB_DIMS": str(MB_DIMS),
        "Natoms": nat,
    }

    breakdown_row = {
        "Reaction": tag,
        "Method": method_label,
        "ForceCalls": force_calls,
        "RotationCalls": rotation_calls,
        "TranslationCalls": translation_calls,
        "UnclassifiedCalls": unclassified_calls,
        "Status": status,
    }

    print(f"    ForceCalls: {force_calls}")
    print(f"    RotationCalls: {rotation_calls}")
    print(f"    TranslationCalls: {translation_calls}")
    print(f"    UnclassifiedCalls: {unclassified_calls}")
    print(f"    Steps: {n_steps}")
    print(f"    FinalEnergy: {final_energy}")
    print(f"    Status: {status}")
    print(f"    Time: {t1 - t0:.4f} s")

    return main_row, breakdown_row


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run MB-25 toy-PES Dimer / LOR-Dimer experiments."
    )

    parser.add_argument(
        "--cases",
        default="R1",
        help="Cases to run, e.g. R1, R1,R9,R25, or all.",
    )
    parser.add_argument(
        "--methods",
        default="dimer,lor",
        help="Methods to run: dimer, lor, or dimer,lor.",
    )
    parser.add_argument(
        "--input-dir",
        default=str(Path(__file__).parent / "inputs"),
        help="Directory containing R*_start_geom.xyz files.",
    )
    parser.add_argument(
        "--output-dir",
        default="results/tables",
        help="Directory for output CSV tables.",
    )
    parser.add_argument(
        "--dll-path",
        default=None,
        help="Path to libdlfind.dll for phase-flag breakdown. "
             "If omitted, uses DLFIND_DLL_PATH or the installed libdlfind package.",
    )
    parser.add_argument(
        "--max-force-calls",
        type=int,
        default=5000,
        help="Maximum allowed energy/gradient callback calls per run.",
    )

    args = parser.parse_args()

    global MAX_FORCE_CALLS
    MAX_FORCE_CALLS = args.max_force_calls

    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    configure_phase_dll(args.dll_path)

    cases = parse_cases(args.cases)
    methods = parse_methods(args.methods)

    print(f"[info] libdlfind loaded from: {libdlfind.__file__}")
    print(f"[info] cases: {cases}")
    print(f"[info] methods: {methods}")
    print(f"[info] input_dir: {input_dir}")
    print(f"[info] output_dir: {output_dir}")

    main_rows = []
    breakdown_rows = []

    for tag in cases:
        for method in methods:
            try:
                main_row, breakdown_row = run_one_case(tag, method, input_dir)
            except FileNotFoundError as exc:
                print(f"[missing input] {exc}")
                method_label = "Dimer" if method == "dimer" else "LOR"
                main_row = {
                    "Reaction": tag,
                    "Method": method_label,
                    "ForceCalls": np.nan,
                    "Steps": np.nan,
                    "FinalEnergy": np.nan,
                    "Status": "MissingInput",
                    "Time": np.nan,
                    "MaxCycle": pick_maxcycle(tag),
                    "MaxForceCalls": MAX_FORCE_CALLS,
                    "MB_DIMS": str(MB_DIMS),
                    "Natoms": np.nan,
                }
                breakdown_row = {
                    "Reaction": tag,
                    "Method": method_label,
                    "ForceCalls": np.nan,
                    "RotationCalls": np.nan,
                    "TranslationCalls": np.nan,
                    "UnclassifiedCalls": np.nan,
                    "Status": "MissingInput",
                }

            main_rows.append(main_row)
            breakdown_rows.append(breakdown_row)

    main_df = pd.DataFrame(main_rows)
    breakdown_df = pd.DataFrame(breakdown_rows)

    main_path = output_dir / "toy_main_table_R1_R25_reproduced.csv"
    breakdown_path = output_dir / "toy_step_breakdown_reproduced.csv"

    main_df.to_csv(main_path, index=False, encoding="utf-8-sig")
    breakdown_df.to_csv(breakdown_path, index=False, encoding="utf-8-sig")

    print("\nSaved:")
    print(f"  {main_path}")
    print(f"  {breakdown_path}")


if __name__ == "__main__":
    main()
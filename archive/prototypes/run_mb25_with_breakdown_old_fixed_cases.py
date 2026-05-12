import time
import numpy as np
import pandas as pd
from pathlib import Path
import ctypes
import os

import libdlfind
from libdlfind.callback import (
    dlf_get_gradient_wrapper,
    dlf_put_coords_wrapper,
    make_dlf_get_params,
)

print(f"成功加载 libdlfind: {libdlfind.__file__}")

# ============================================================
# 1) Phase flag DLL binding (Build A)
# ============================================================
DLL_PATH = os.environ.get("DLFIND_DLL_PATH", "")
if not DLL_PATH or not os.path.exists(DLL_PATH):
    raise FileNotFoundError(
        "Cannot find libdlfind.dll. Set environment variable DLFIND_DLL_PATH "
        "to the rebuilt DLL path, for example: "
        "set DLFIND_DLL_PATH=D:\\Anaconda\\envs\\dlfind-test\\Lib\\site-packages\\libdlfind\\libdlfind.dll"
    )
# 在 e_g_func 里最开头加入

_phase_dll = ctypes.CDLL(DLL_PATH)
_phase_dll.get_dlf_phase_flag.restype = ctypes.c_int

# ============================================================
# 2) Global counters (ForceCalls + breakdown)
# ============================================================
force_calls = 0
rotation_calls = 0
translation_calls = 0

MAX_FORCE_CALLS = 5000  # 防止假死/无限调用
# 在 e_g_func 里最开头加入

def reset_counters():
    global force_calls, rotation_calls, translation_calls
    force_calls = 0
    rotation_calls = 0
    translation_calls = 0


# ============================================================
# 3) Müller–Brown PES (projection dims)
# ============================================================
MB_DIMS = (0, 1)  # 默认用 coords_flat[0], coords_flat[1] 当作 (x,y)

def muller_brown_logic(x, y):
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
    return energy, gx, gy


def compute_energy_and_gradient(coords_flat: np.ndarray):
    """
    用 Müller–Brown 当测试势能:
    - 只取 coords_flat[MB_DIMS[0]], coords_flat[MB_DIMS[1]] 作为 (x,y)
    - 其它方向梯度设为 0
    """
    coords_flat = np.array(coords_flat, dtype=float)

    x = float(coords_flat[MB_DIMS[0]])
    y = float(coords_flat[MB_DIMS[1]])

    e, gx, gy = muller_brown_logic(x, y)

    grad = np.zeros_like(coords_flat)
    grad[MB_DIMS[0]] = gx
    grad[MB_DIMS[1]] = gy
    return float(e), grad


# ============================================================
# 4) Callback: Energy/Gradient (with breakdown)
# ============================================================
@dlf_get_gradient_wrapper
def e_g_func(coords: np.ndarray, iimage: int, kiter: int):
    global force_calls, rotation_calls, translation_calls

    # total calls
    force_calls += 1
    if force_calls > MAX_FORCE_CALLS:
        raise RuntimeError(f"Force call limit exceeded: {MAX_FORCE_CALLS}")

    # breakdown by phase flag from Fortran
    try:
        phase = int(_phase_dll.get_dlf_phase_flag())
    except Exception:
        phase = 0

    if phase == 1:
        rotation_calls += 1
    elif phase == 2:
        translation_calls += 1
    # else: phase==0 unknown, ignore

    e, g = compute_energy_and_gradient(coords.reshape(-1))
    return e, g.reshape(coords.shape)


# ============================================================
# 5) Callback: store trajectory (optional)
# ============================================================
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
# 6) I/O: load geometry
# ============================================================
def load_xyz_geom(tag: str):
    xyz_path = Path(__file__).parent / f"{tag}_start_geom.xyz"
    text = xyz_path.read_text(encoding="utf-8", errors="ignore")
    lines = text.strip().splitlines()
    n = int(lines[0])

    symbols = []
    coords = []
    for line in lines[2:2+n]:
        parts = line.split()
        symbols.append(parts[0])
        coords.append([float(parts[1]), float(parts[2]), float(parts[3])])

    coords = np.array(coords, dtype=float).reshape(-1)
    return symbols, coords


def pick_maxcycle(tag: str) -> int:
    if tag == "R1":
        return 50
    if tag == "R9":
        return 500
    return 300


# ============================================================
# 7) Run one reaction + method
# ============================================================
def run_benchmark(reaction_id: int, method: str = "dimer"):
    reset_counters()

    tag = f"R{reaction_id}"
    print(f"\n>>> 开始测试: {tag} | 方法: {method}")

    symbols, coords_flat = load_xyz_geom(tag)
    nat = len(symbols)
    nvar = nat * 3
    print(f"    原子数: {nat}, 自由度: {nvar}")

    if method == "dimer":
        iopt = 1
    elif method == "lor":
        iopt = 20
    else:
        raise ValueError(f"Unknown method: {method}")

    maxcycle = pick_maxcycle(tag)

    coords_mat = coords_flat.reshape(nat, 3)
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
        *args, traj_energies=traj_energies, traj_coords=traj_coords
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
    except Exception as e:
        print(f"  -> 计算异常: {e}")
        status = "Failed"
    t1 = time.time()

    final_energy = traj_energies[-1] if traj_energies else None

    print(f"    Force Calls = {force_calls}")
    print(f"    Rotation Calls = {rotation_calls}")
    print(f"    Translation Calls = {translation_calls}")
    print(f"    总步数 = {len(traj_energies)}")
    if final_energy is not None:
        print(f"    最终能量 = {final_energy:.6f}")
    print(f"    状态 = {status}, 耗时 = {t1 - t0:.4f} s")

    # Main results row (compatible with your previous outputs)
    main_row = {
        "Reaction": tag,
        "Method": method,
        "ForceCalls": force_calls,
        "Steps": len(traj_energies),
        "FinalEnergy": final_energy,
        "Status": status,
        "Time": t1 - t0,
        "MaxCycle": maxcycle,
        "MaxForceCalls": MAX_FORCE_CALLS,
        "MB_DIMS": str(MB_DIMS),
        "Natoms": nat,
    }

    # Breakdown row (for Figure T4)
    breakdown_row = {
        "Reaction": tag,
        "Method": "Dimer" if method == "dimer" else "LOR",
        "RotationCalls": rotation_calls,
        "TranslationCalls": translation_calls,
        "TotalCalls": rotation_calls + translation_calls,
        "Status": status,
    }

    return main_row, breakdown_row


# ============================================================
# 8) Main: run representative cases only (R1, R9, R25)
# ============================================================
if __name__ == "__main__":
    methods = ["dimer", "lor"]

    # Only representative cases for breakdown chart
    CASES = [1, 9, 25]

    results_main = []
    results_breakdown = []

    base_dir = Path(__file__).parent

    for rid in CASES:
        tag = f"R{rid}"
        xyz_file = base_dir / f"{tag}_start_geom.xyz"
        if not xyz_file.exists():
            print(f"\n>>> 跳过 {tag}：缺少文件 {xyz_file.name}")
            continue

        for m in methods:
            main_row, breakdown_row = run_benchmark(rid, m)
            results_main.append(main_row)
            results_breakdown.append(breakdown_row)

    df_main = pd.DataFrame(results_main)
    df_break = pd.DataFrame(results_breakdown)

    out_main = base_dir / "baker_R1_R25_dimer_lor_results_v2.csv"
    df_main.to_csv(out_main, index=False, encoding="utf-8-sig")

    os.makedirs(base_dir / "data", exist_ok=True)
    out_break = base_dir / "data" / "toy_step_breakdown_v2.csv"
    df_break.to_csv(out_break, index=False, encoding="utf-8-sig")

    print("\n=== 主结果表（本次只跑 R1/R9/R25，前 10 行） ===")
    print(df_main.head(10))
    print(f"\n主结果保存到: {out_main}")

    print("\n=== 分解表（Rotation/Translation） ===")
    print(df_break)
    print(f"\n分解表保存到: {out_break}")

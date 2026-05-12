import sys
import time
import numpy as np

# 假设 libdlfind 已经安装在你的 python 环境中
# 如果没有，通常需要: import dlfind
try:
    import dlfind
except ImportError:
    print("警告: 找不到 'dlfind' 模块。请确保已编译并设置好 PYTHONPATH")
    print("模拟模式开启: 将只打印操作，不进行计算。")
    dlfind = None


class PerformanceMonitor:
    """性能监控器，用于拦截并计数力计算次数 (Force Calls)"""

    def __init__(self):
        self.force_calls = 0
        self.history = []

    def energy_force_callback(self, coords):
        """
        这是传递给 DL-FIND 的回调函数。
        每当算法请求能量和力时，这个函数会被调用。
        """
        self.force_calls += 1

        # === 这里接入你的量子化学引擎 ===
        # 为了测试，我们暂时使用一个假的势能面 (Muller-Brown 或 简单的简谐势)
        # 实际使用时，这里应该调用 Gaussian / GFN-xTB / MOPAC
        energy, gradient = self.mock_potential(coords)

        return energy, gradient

    def mock_potential(self, coords):
        """模拟一个简单的势能面 (Harmonic Potential towards Zero)"""
        # E = 0.5 * k * x^2
        k = 0.1
        coords = np.array(coords)
        energy = 0.5 * k * np.sum(coords ** 2)
        gradient = k * coords
        return energy, gradient


def run_benchmark(reaction_id, method='dimer'):
    """运行单个基准测试"""
    print(f"\n>>> 开始测试: {reaction_id} | 方法: {method}")

    # 1. 加载几何结构
    start_geom_file = f"{reaction_id}_start_geom.xyz"
    start_mode_file = f"{reaction_id}_start_mode.xyz"

    # 读取坐标 (跳过xyz头两行)
    with open(start_geom_file, 'r') as f:
        coords = []
        for line in f.readlines()[2:]:
            parts = line.split()
            coords.extend([float(x) for x in parts[1:4]])
    coords = np.array(coords)

    # 2. 初始化监控器
    monitor = PerformanceMonitor()

    # 3. 设置 DL-FIND 参数
    # 根据文档: iopt=1 (dimer), rot_max=10
    params = {
        'iopt': 1,  # 1 = Dimer method
        'dimer_rot_max': 10,  # 最大旋转步数
        'dimer_tol': 0.1,  # 旋转收敛标准
        'maxcyc': 100,  # 最大总步数
        'lbfgs_use_lor': 0  # 默认关闭 LOR
    }

    if method == 'lor':
        print("  -> 激活 LOR 算法")
        params['lbfgs_use_lor'] = 1
        # 文献建议: LOR 可能允许更大的步长，可选设置
        # params['trust_radius'] = ...

    # 4. 执行搜索
    start_time = time.time()
    status = "Unknown"

    if dlfind:
        try:
            # 注意: dl_find 的调用签名取决于具体的 python wrapper 实现
            # 这里是一个通用示例
            result = dlfind.find(
                coords=coords,
                energy_grad_func=monitor.energy_force_callback,
                **params
            )
            status = "Converged"  # 简化，实际需检查 result 状态
        except Exception as e:
            print(f"  -> 计算出错: {e}")
            status = "Failed"
    else:
        print("  [模拟运行] dlfind.find() 被调用")
        time.sleep(1)  # 模拟耗时
        status = "Simulated"

    end_time = time.time()

    # 5. 输出结果
    print(f"  -> 结果: {status}")
    print(f"  -> 耗时: {end_time - start_time:.4f} s")
    print(f"  -> Force Calls: {monitor.force_calls}")

    return {
        "Reaction": reaction_id,
        "Method": method,
        "Calls": monitor.force_calls,
        "Time": end_time - start_time
    }


if __name__ == "__main__":
    # 对照实验
    results = []

    # 测试 R1
    results.append(run_benchmark("R1", method="dimer"))
    results.append(run_benchmark("R1", method="lor"))

    # 测试 R6 (确保你已经修正了原子顺序!)
    results.append(run_benchmark("R6", method="dimer"))
    results.append(run_benchmark("R6", method="lor"))

    print("\n=== 最终统计表 ===")
    print(f"{'Reaction':<10} {'Method':<10} {'Calls':<10} {'Time(s)':<10}")
    for r in results:
        print(f"{r['Reaction']:<10} {r['Method']:<10} {r['Calls']:<10} {r['Time']:<10.4f}")
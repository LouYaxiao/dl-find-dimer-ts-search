import os
import pandas as pd
import matplotlib.pyplot as plt

# ================================
# 1. 文件路径
# ================================
CSV_PATH = r"C:\work\dlfind_src\libdlfind-main\libdlfind-main\test\Bakertest\data\toy_step_breakdown_v3.csv"   # 如果不在同目录，改成绝对路径
OUT_DIR = "figures/toy"
os.makedirs(OUT_DIR, exist_ok=True)

# ================================
# 2. 读取数据
# ================================
df = pd.read_csv(CSV_PATH)

required_cols = {"Reaction", "Method", "RotationCalls", "TranslationCalls"}
missing = required_cols - set(df.columns)
if missing:
    raise ValueError(f"CSV 缺少必要列: {missing}")

# 只画指定顺序的反应
reactions = ["R1", "R9", "R25"]
methods = ["Dimer", "LOR"]

# ================================
# 3. 整理数据
# ================================
rot = {m: [] for m in methods}
tra = {m: [] for m in methods}

for r in reactions:
    for m in methods:
        row = df[(df["Reaction"] == r) & (df["Method"] == m)]
        if row.empty:
            raise ValueError(f"缺少数据: Reaction={r}, Method={m}")
        rot[m].append(float(row["RotationCalls"].iloc[0]))
        tra[m].append(float(row["TranslationCalls"].iloc[0]))

# ================================
# 4. 画堆叠柱状图
# ================================
x = range(len(reactions))
width = 0.35

fig, ax = plt.subplots(figsize=(8, 4.8))

# Dimer
ax.bar(
    [i - width/2 for i in x],
    rot["Dimer"],
    width,
    label="Rotation calls (Dimer)"
)
ax.bar(
    [i - width/2 for i in x],
    tra["Dimer"],
    width,
    bottom=rot["Dimer"],
    label="Translation calls (Dimer)"
)

# LOR
ax.bar(
    [i + width/2 for i in x],
    rot["LOR"],
    width,
    label="Rotation calls (LOR)"
)
ax.bar(
    [i + width/2 for i in x],
    tra["LOR"],
    width,
    bottom=rot["LOR"],
    label="Translation calls (LOR)"
)

# ================================
# 5. 美化
# ================================
ax.set_xticks(list(x))
ax.set_xticklabels(reactions)
ax.set_ylabel("ForceCalls")
ax.set_xlabel("Case")
ax.set_title("Rotation–Translation Breakdown of ForceCalls (Toy PES)")

ax.legend(ncol=2, fontsize=9)
ax.grid(axis="y", linestyle="--", alpha=0.4)

plt.tight_layout()

# ================================
# 6. 保存
# ================================
pdf_path = os.path.join(OUT_DIR, "FigureT4_step_breakdown_stacked.pdf")
png_path = os.path.join(OUT_DIR, "FigureT4_step_breakdown_stacked.png")

plt.savefig(pdf_path)
plt.savefig(png_path, dpi=300)
plt.close()

print("Saved:")
print(pdf_path)
print(png_path)

import csv
import os
import matplotlib.pyplot as plt
import numpy as np

csv_path = "results/performance.csv"
output_dir = "report/graphs"
os.makedirs(output_dir, exist_ok=True)

data = {}

with open(csv_path, newline="") as file:
    reader = csv.DictReader(file)
    for row in reader:
        if not row["rows"].isdigit() or not row["cols"].isdigit():
            continue

        key = (int(row["rows"]), int(row["cols"]))
        data.setdefault(key, []).append(row)

matrices = sorted(data.keys())
labels = [f"{r} x {c}" for r, c in matrices]

def average(matrix, field):
    values = [float(row[field]) for row in data[matrix]]
    return np.mean(values)

soft_basic = [average(m, "softmax_basic_ms") for m in matrices]
soft_warp = [average(m, "softmax_warp_ms") for m in matrices]
layer_basic = [average(m, "layernorm_basic_ms") for m in matrices]
layer_warp = [average(m, "layernorm_warp_ms") for m in matrices]

x = np.arange(len(matrices))
width = 0.35

plt.figure(figsize=(9, 5))
plt.bar(x - width/2, soft_basic, width, label="Shared-memory")
plt.bar(x + width/2, soft_warp, width, label="Warp-level")
plt.xticks(x, labels)
plt.xlabel("Matrix Size")
plt.ylabel("Average Execution Time (ms)")
plt.title("Softmax: Shared-Memory vs Warp-Level Reduction")
plt.legend()
plt.tight_layout()
plt.savefig(f"{output_dir}/softmax_comparison.png", dpi=300)
plt.close()

plt.figure(figsize=(9, 5))
plt.bar(x - width/2, layer_basic, width, label="Shared-memory")
plt.bar(x + width/2, layer_warp, width, label="Warp-level")
plt.xticks(x, labels)
plt.xlabel("Matrix Size")
plt.ylabel("Average Execution Time (ms)")
plt.title("LayerNorm: Shared-Memory vs Warp-Level Reduction")
plt.legend()
plt.tight_layout()
plt.savefig(f"{output_dir}/layernorm_comparison.png", dpi=300)
plt.close()

soft_speedup = [b / w for b, w in zip(soft_basic, soft_warp)]
layer_speedup = [b / w for b, w in zip(layer_basic, layer_warp)]

plt.figure(figsize=(9, 5))
plt.plot(labels, soft_speedup, marker="o", label="Softmax")
plt.plot(labels, layer_speedup, marker="s", label="LayerNorm")
plt.axhline(1.0, linestyle="--", label="Equal performance")
plt.xlabel("Matrix Size")
plt.ylabel("Speedup (Shared / Warp)")
plt.title("Warp-Level Reduction Speedup")
plt.legend()
plt.tight_layout()
plt.savefig(f"{output_dir}/warp_speedup.png", dpi=300)
plt.close()

plt.figure(figsize=(10, 5))
plt.plot(labels, soft_basic, marker="o", label="Softmax Shared")
plt.plot(labels, soft_warp, marker="o", label="Softmax Warp")
plt.plot(labels, layer_basic, marker="s", label="LayerNorm Shared")
plt.plot(labels, layer_warp, marker="s", label="LayerNorm Warp")
plt.xlabel("Matrix Size")
plt.ylabel("Average Execution Time (ms)")
plt.title("CUDA Reduction Performance Across Matrix Sizes")
plt.legend()
plt.tight_layout()
plt.savefig(f"{output_dir}/overall_performance.png", dpi=300)
plt.close()

print("All 4 graphs generated successfully.")
for name in os.listdir(output_dir):
    print(name)

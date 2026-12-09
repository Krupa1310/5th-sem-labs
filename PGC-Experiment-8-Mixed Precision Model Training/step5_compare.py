import pandas as pd
import matplotlib.pyplot as plt

data = pd.read_csv("results.csv")

print("\nExperiment Results:")
print(data.to_string(index=False))

metrics = [
    ("time_seconds", "Training Time (seconds)", "training_time.png"),
    ("peak_memory_mb", "Peak GPU Memory (MB)", "gpu_memory.png"),
    ("accuracy", "Test Accuracy (%)", "accuracy.png")
]

for column, ylabel, filename in metrics:
    pivot = data.pivot(
        index="batch_size",
        columns="mode",
        values=column
    )

    pivot.plot(kind="bar", figsize=(8, 5))
    plt.title(ylabel + " Comparison")
    plt.xlabel("Batch Size")
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(filename)
    plt.close()

print("\nComparison graphs saved.")

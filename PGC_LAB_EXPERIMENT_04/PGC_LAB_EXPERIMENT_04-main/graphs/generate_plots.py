"""Plot repeated compare_numa timings from the screenshot transcription."""
import csv
from pathlib import Path
from statistics import median

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

graph_dir = Path(__file__).resolve().parent
with (graph_dir.parent / "results/execution_timing_summary.csv").open(
    newline="", encoding="utf-8"
) as file:
    repeated = [
        row
        for row in csv.DictReader(file)
        if row["program"] == "compare_numa" and row["run"] in {"1", "2", "3"}
    ]

fig, (sharing, sweep) = plt.subplots(1, 2, figsize=(10, 4.4), layout="constrained")
fig.suptitle("Experiment 04 | Repeated benchmark timings", weight="bold")
threads = [1, 2, 4]
for layout, color, offset in [("adjacent", "#304C89", -0.15), ("padded", "#008479", 0.15)]:
    times = [
        [float(row["time_s"]) * 1000 for row in repeated
         if row["layout"] == layout and int(row["threads"]) == count]
        for count in threads
    ]
    positions = [index + offset for index in range(len(threads))]
    sharing.bar(positions, [median(group) for group in times], width=0.28,
                label=f"{layout.title()} median", color=color)
    for position, group in zip(positions, times):
        sharing.scatter([position - 0.055, position, position + 0.055], group,
                        color="white", edgecolors="#222222", linewidths=0.6, s=19, zorder=3)
sharing.set_title("False sharing · 100 million increments")
sharing.set_xticks(range(len(threads)), threads)
sharing.set_ylim(0, 25)
sharing.legend(frameon=False, loc="upper right")

for run, color, marker in [("1", "#304C89", "o"), ("2", "#008479", "s")]:
    samples = sorted(
        (int(row["threads"]), float(row["time_s"]) * 1000)
        for row in repeated if row["run"] == run and not row["layout"]
    )
    sweep.plot(*zip(*samples), marker=marker, color=color, label=f"Run {run}")
sweep.set_title("Memory sweep · 512 MB, four passes")
sweep.set_xticks([1, 2])
sweep.set_xlim(0.8, 2.2)
sweep.set_ylim(0, 130)
sweep.yaxis.set_major_locator(MultipleLocator(25))
sweep.legend(frameon=False, loc="lower left")

for axis in (sharing, sweep):
    axis.set_xlabel("Threads")
    axis.set_ylabel("Runtime (ms)")
    axis.set_axisbelow(True)
    axis.grid(axis="y", alpha=0.2)
    axis.spines[["top", "right"]].set_visible(False)

fig.savefig(graph_dir / "benchmark_timings.png", dpi=160)

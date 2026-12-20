
import os
import matplotlib.pyplot as plt


def generate_comparison_graphs(all_metrics):

    os.makedirs("results", exist_ok=True)

    algorithms = list(all_metrics.keys())

    graph_metrics = [
        {
            "key": "average_waiting_time",
            "title": "Average Waiting Time Comparison",
            "ylabel": "Waiting Time (seconds)",
            "filename": "waiting_time_comparison.png"
        },
        {
            "key": "average_inference_latency",
            "title": "Average Inference Latency Comparison",
            "ylabel": "Latency (seconds)",
            "filename": "inference_latency_comparison.png"
        },
        {
            "key": "throughput",
            "title": "Throughput Comparison",
            "ylabel": "Requests per Second",
            "filename": "throughput_comparison.png"
        },
        {
            "key": "fairness_index",
            "title": "Service-Rate Fairness Comparison",
            "ylabel": "Jain's Fairness Index",
            "filename": "service_fairness_comparison.png"
        },
        {
            "key": "waiting_time_fairness_index",
            "title": "Waiting-Time Fairness Comparison",
            "ylabel": "Jain's Fairness Index",
            "filename": "waiting_fairness_comparison.png"
        },
        {
            "key": "average_gpu_utilization",
            "title": "GPU Utilization Comparison",
            "ylabel": "GPU Utilization (%)",
            "filename": "gpu_utilization_comparison.png"
        }
    ]

    for graph in graph_metrics:

        values = [
            all_metrics[name].get(graph["key"])
            for name in algorithms
        ]

        if any(value is None for value in values):
            print(
                f"Skipping {graph['title']}: "
                "some measurements are unavailable."
            )
            continue

        plt.figure(figsize=(9, 5))

        bars = plt.bar(algorithms, values)

        plt.title(graph["title"])
        plt.xlabel("Scheduling Algorithm")
        plt.ylabel(graph["ylabel"])
        plt.grid(axis="y", linestyle="--", alpha=0.4)

        for bar, value in zip(bars, values):
            plt.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height(),
                f"{value:.4f}",
                ha="center",
                va="bottom"
            )

        plt.tight_layout()

        output_path = os.path.join(
            "results",
            graph["filename"]
        )

        plt.savefig(output_path, dpi=300)
        plt.close()

        print("Graph saved:", output_path)

    print("\nAll available comparison graphs generated.")

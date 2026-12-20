
import time
import torch
import math
from collections import Counter

from model_loader import load_models
from inference import (
    run_efficientnet,
    run_yolo,
    run_distilbert
)
from workload import generate_workload
from scheduler import (
    FCFSScheduler,
    RoundRobinScheduler,
    FairScheduler
)
from metrics import calculate_metrics, display_metrics
from gpu_monitor import GPUMonitor
from plot_results import generate_comparison_graphs


IMAGE_PATH = "datasets/test_image.jpg"
REQUESTS_PER_MODEL = 100

EXPECTED_MODELS = [
    "efficientnet",
    "yolo",
    "distilbert"
]


def execute_inference(request, loaded_models):

    model_name = request["model"]
    device = loaded_models["device"]

    if model_name == "efficientnet":
        return run_efficientnet(
            loaded_models["efficientnet"],
            request["input"],
            device
        )

    elif model_name == "yolo":
        return run_yolo(
            loaded_models["yolo"],
            request["input"]
        )

    elif model_name == "distilbert":
        return run_distilbert(
            loaded_models["distilbert"],
            loaded_models["tokenizer"],
            request["input"],
            device
        )

    raise ValueError(f"Unknown model: {model_name}")


def validate_results(results, metrics):

    print("\n---------- VALIDATION ----------")

    counts = Counter(
        result["model"] for result in results
    )

    valid = True

    expected_total = REQUESTS_PER_MODEL * len(EXPECTED_MODELS)

    if len(results) == expected_total:
        print("[PASS] Total request count:", len(results))
    else:
        print(
            "[FAIL] Expected", expected_total,
            "requests, received", len(results)
        )
        valid = False

    for model in EXPECTED_MODELS:

        count = counts.get(model, 0)

        if count == REQUESTS_PER_MODEL:
            print(f"[PASS] {model}: {count} requests")
        else:
            print(
                f"[FAIL] {model}: expected "
                f"{REQUESTS_PER_MODEL}, received {count}"
            )
            valid = False

    timing_valid = all(
        math.isfinite(result["waiting_time"])
        and math.isfinite(result["inference_latency"])
        and result["waiting_time"] >= 0
        and result["inference_latency"] > 0
        for result in results
    )

    if timing_valid:
        print("[PASS] Timing measurements are valid.")
    else:
        print("[FAIL] Invalid timing measurements detected.")
        valid = False

    # Validate existing service-rate fairness.
    fairness = metrics["fairness_index"]

    if math.isfinite(fairness) and 0 <= fairness <= 1:
        print("[PASS] Service-rate fairness index is valid.")
    else:
        print("[FAIL] Service-rate fairness index is invalid.")
        valid = False

    # Validate new waiting-time fairness.
    waiting_fairness = metrics["waiting_time_fairness_index"]

    if math.isfinite(waiting_fairness) and 0 <= waiting_fairness <= 1:
        print("[PASS] Waiting-time fairness index is valid.")
    else:
        print("[FAIL] Waiting-time fairness index is invalid.")
        valid = False

    if metrics["average_gpu_utilization"] is not None:
        print("[PASS] GPU utilization was measured.")
        print("[PASS] GPU memory was measured.")
    else:
        print("[WARNING] GPU monitoring returned no measurements.")

    print(
        "Validation result:",
        "PASSED" if valid else "FAILED"
    )

    return valid


def run_experiment(name, scheduler, loaded_models):

    device = loaded_models["device"]

    requests = generate_workload(
        IMAGE_PATH,
        total_per_model=REQUESTS_PER_MODEL
    )

    for request in requests:
        scheduler.add_request(request)

    print(f"\nStarting {name} experiment...")

    gpu_monitor = GPUMonitor(interval=0.1)
    gpu_monitor.start()

    if device.type == "cuda":
        torch.cuda.synchronize(device)

    start_time = time.perf_counter()

    results = scheduler.run(
        lambda request: execute_inference(
            request, loaded_models
        ),
        device=device
    )

    if device.type == "cuda":
        torch.cuda.synchronize(device)

    total_execution_time = time.perf_counter() - start_time

    gpu_stats = gpu_monitor.stop()

    metrics = calculate_metrics(
        results,
        total_execution_time
    )

    metrics.update(gpu_stats)

    print(f"\n{name} experiment completed.")
    print(
        "Total execution time:",
        round(total_execution_time, 3),
        "seconds"
    )

    display_metrics(name, metrics)

    print("\nGPU measurements:")

    if metrics["average_gpu_utilization"] is not None:
        print(
            "Average GPU utilization:",
            round(metrics["average_gpu_utilization"], 2),
            "%"
        )
        print(
            "Average GPU memory:",
            round(metrics["average_gpu_memory_used"], 2),
            "MiB"
        )
        print(
            "Peak GPU memory:",
            round(metrics["peak_gpu_memory_used"], 2),
            "MiB"
        )
    else:
        print("GPU measurements unavailable.")

    validation_passed = validate_results(results, metrics)

    return metrics, validation_passed


def select_best_algorithm(all_metrics, all_validations):

    print("\n==========================================")
    print("       AUTOMATIC ALGORITHM SELECTION")
    print("==========================================")

    valid_algorithms = {
        name: metrics
        for name, metrics in all_metrics.items()
        if all_validations.get(name, False)
    }

    if not valid_algorithms:
        print("No algorithm can be selected.")
        print("Reason: All experiments failed validation.")
        return

    # Rank algorithms on the three original performance metrics.
    waiting_rank = sorted(
        valid_algorithms,
        key=lambda name: valid_algorithms[name]["average_waiting_time"]
    )

    latency_rank = sorted(
        valid_algorithms,
        key=lambda name: valid_algorithms[name]["average_inference_latency"]
    )

    throughput_rank = sorted(
        valid_algorithms,
        key=lambda name: valid_algorithms[name]["throughput"],
        reverse=True
    )

    # Lower combined rank is better.
    scores = {}

    for name in valid_algorithms:
        scores[name] = (
            waiting_rank.index(name) + 1
            + latency_rank.index(name) + 1
            + throughput_rank.index(name) + 1
        )

    best_algorithm = min(
        scores,
        key=scores.get
    )

    best_metrics = valid_algorithms[best_algorithm]

    print("\nPrimary selection criteria:")
    print("1. Average waiting time (lower is better)")
    print("2. Average inference latency (lower is better)")
    print("3. Overall throughput (higher is better)")

    print("\nCombined performance ranking:")

    for name, score in sorted(
        scores.items(),
        key=lambda item: item[1]
    ):
        print(f"{name}: Score = {score}")

    print("\n==========================================")
    print("          BEST ALGORITHM SELECTED")
    print("==========================================")

    print("\nSelected Algorithm:", best_algorithm.upper())

    print("\nReason for selection:")

    if best_algorithm == waiting_rank[0]:
        print(
            "- Lowest average waiting time:",
            round(best_metrics["average_waiting_time"], 6),
            "seconds"
        )

    if best_algorithm == latency_rank[0]:
        print(
            "- Lowest average inference latency:",
            round(best_metrics["average_inference_latency"], 6),
            "seconds"
        )

    if best_algorithm == throughput_rank[0]:
        print(
            "- Highest overall throughput:",
            round(best_metrics["throughput"], 3),
            "requests/second"
        )

    print("\nFairness comparison:")

    for name, metrics in valid_algorithms.items():
        print(
            f"{name}: Service-rate fairness = "
            f"{metrics['fairness_index']:.4f} | "
            f"Waiting-time fairness = "
            f"{metrics['waiting_time_fairness_index']:.4f}"
        )

    fairest_service_algorithm = max(
        valid_algorithms,
        key=lambda name: valid_algorithms[name]["fairness_index"]
    )

    fairest_waiting_algorithm = max(
        valid_algorithms,
        key=lambda name: valid_algorithms[name]["waiting_time_fairness_index"]
    )

    print("\nFairness results:")

    print(
        f"Highest service-rate fairness: {fairest_service_algorithm} "
        f"({valid_algorithms[fairest_service_algorithm]['fairness_index']:.4f})"
    )

    print(
        f"Highest waiting-time fairness: {fairest_waiting_algorithm} "
        f"({valid_algorithms[fairest_waiting_algorithm]['waiting_time_fairness_index']:.4f})"
    )

    print(
        "\nThe selected algorithm prioritizes overall performance, "
        "not fairness alone."
    )

    print("\n==========================================")


def main():

    print("\n==========================================")
    print(" MULTI-MODEL GPU INFERENCE WITH FAIR SCHEDULING")
    print("==========================================")

    loaded_models = load_models()

    experiments = [
        (
            "FCFS",
            FCFSScheduler()
        ),
        (
            "Round Robin",
            RoundRobinScheduler()
        ),
        (
            "Fair Scheduling",
            FairScheduler(
                weights={
                    "efficientnet": 1,
                    "yolo": 1,
                    "distilbert": 1
                }
            )
        )
    ]

    all_metrics = {}
    all_validations = {}

    for name, scheduler in experiments:

        metrics, passed = run_experiment(
            name,
            scheduler,
            loaded_models
        )

        all_metrics[name] = metrics
        all_validations[name] = passed

    print("\n==========================================")
    print("             FINAL COMPARISON")
    print("==========================================")

    header = (
        f"{'Algorithm':<19}"
        f"{'Wait(s)':<12}"
        f"{'Latency(s)':<13}"
        f"{'Throughput':<13}"
        f"{'Service Fair':<14}"
        f"{'Wait Fair':<12}"
        f"{'GPU Util(%)':<13}"
        f"{'GPU Mem(MiB)':<14}"
    )

    print("\n" + header)
    print("-" * len(header))

    for name, metrics in all_metrics.items():

        utilization = metrics["average_gpu_utilization"]
        memory = metrics["average_gpu_memory_used"]

        utilization_text = (
            f"{utilization:.2f}"
            if utilization is not None else "N/A"
        )

        memory_text = (
            f"{memory:.2f}"
            if memory is not None else "N/A"
        )

        print(
            f"{name:<19}"
            f"{metrics['average_waiting_time']:<12.5f}"
            f"{metrics['average_inference_latency']:<13.5f}"
            f"{metrics['throughput']:<13.3f}"
            f"{metrics['fairness_index']:<14.4f}"
            f"{metrics['waiting_time_fairness_index']:<12.4f}"
            f"{utilization_text:<13}"
            f"{memory_text:<14}"
        )

    print("\n---------- OVERALL VALIDATION ----------")

    for name, passed in all_validations.items():
        print(
            name,
            ":",
            "PASSED" if passed else "FAILED"
        )

    if all(all_validations.values()):
        print("\nAll experiment validation checks passed.")
    else:
        print("\nSome validation checks failed. Inspect the output above.")

    select_best_algorithm(all_metrics, all_validations)

    generate_comparison_graphs(all_metrics)


if __name__ == "__main__":
    main()

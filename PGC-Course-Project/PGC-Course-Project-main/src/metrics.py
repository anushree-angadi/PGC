
from collections import defaultdict


def calculate_metrics(results, total_execution_time):

    if not results:
        raise ValueError("No inference results available.")

    if total_execution_time <= 0:
        raise ValueError("Execution time must be positive.")

    total_requests = len(results)

    # 1. Average waiting time
    average_waiting_time = (
        sum(r["waiting_time"] for r in results)
        / total_requests
    )

    # 2. Average inference latency
    average_inference_latency = (
        sum(r["inference_latency"] for r in results)
        / total_requests
    )

    # 3. Overall throughput
    throughput = total_requests / total_execution_time

    # 4. Collect per-model statistics
    model_counts = defaultdict(int)
    model_service_times = defaultdict(float)
    model_waiting_times = defaultdict(float)

    for result in results:
        model = result["model"]

        model_counts[model] += 1
        model_service_times[model] += result["inference_latency"]
        model_waiting_times[model] += result["waiting_time"]

    # 5. Per-model service rate
    per_model_service_rate = {}

    for model in model_counts:
        service_time = model_service_times[model]

        per_model_service_rate[model] = (
            model_counts[model] / service_time
            if service_time > 0 else 0.0
        )

    # 6. Per-model average waiting time
    per_model_average_waiting_time = {
        model: model_waiting_times[model] / model_counts[model]
        for model in model_counts
    }

    # 7. Existing Jain's Fairness Index (service rates)
    service_rates = list(per_model_service_rate.values())

    numerator = sum(service_rates) ** 2
    denominator = len(service_rates) * sum(
        value ** 2 for value in service_rates
    )

    fairness_index = (
        numerator / denominator if denominator > 0 else 0.0
    )

    # 8. Waiting-time fairness
    # Lower waiting times are better, so use inverse waiting time.
    waiting_scores = [
        1.0 / (value + 1e-9)
        for value in per_model_average_waiting_time.values()
    ]

    numerator = sum(waiting_scores) ** 2
    denominator = len(waiting_scores) * sum(
        value ** 2 for value in waiting_scores
    )

    waiting_time_fairness_index = (
        numerator / denominator if denominator > 0 else 0.0
    )

    return {
        "total_requests": total_requests,
        "average_waiting_time": average_waiting_time,
        "average_inference_latency": average_inference_latency,
        "throughput": throughput,
        "per_model_service_rate": dict(per_model_service_rate),
        "fairness_index": fairness_index,
        "per_model_average_waiting_time": dict(
            per_model_average_waiting_time
        ),
        "waiting_time_fairness_index": waiting_time_fairness_index
    }


def display_metrics(name, metrics):

    print(f"\n========== {name} METRICS ==========")

    print("Total requests:", metrics["total_requests"])

    print(
        "Average waiting time:",
        round(metrics["average_waiting_time"], 6),
        "seconds"
    )

    print(
        "Average inference latency:",
        round(metrics["average_inference_latency"], 6),
        "seconds"
    )

    print(
        "Overall throughput:",
        round(metrics["throughput"], 3),
        "requests/second"
    )

    print("\nPer-model service rate:")

    for model, value in metrics["per_model_service_rate"].items():
        print(model, ":", round(value, 3))

    print(
        "\nJain's Fairness Index (service rates):",
        round(metrics["fairness_index"], 4)
    )

    print("\nPer-model average waiting time:")

    for model, value in metrics["per_model_average_waiting_time"].items():
        print(model, ":", round(value, 6), "seconds")

    print(
        "\nJain's Fairness Index (waiting-time fairness):",
        round(metrics["waiting_time_fairness_index"], 4)
    )

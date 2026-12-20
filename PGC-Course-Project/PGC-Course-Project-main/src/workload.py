
import time


def generate_workload(image_path, total_per_model=100):

    requests = []

    # Use one common arrival time because all requests
    # are submitted together in this experiment.
    arrival_time = time.perf_counter()

    test_texts = [
        "This product is excellent and I really like it.",
        "The service was disappointing and very poor.",
        "I am happy with the quality.",
        "This experience was terrible.",
        "The results are impressive and satisfying.",
        "I would not recommend this product.",
        "Everything worked perfectly.",
        "I am unhappy with the overall experience.",
        "The performance is amazing.",
        "This was a waste of time."
    ]

    request_id = 1

    # EfficientNet-B0 requests
    for _ in range(total_per_model):
        requests.append({
            "request_id": request_id,
            "model": "efficientnet",
            "input": image_path,
            "arrival_time": arrival_time
        })
        request_id += 1

    # YOLO11s requests
    for _ in range(total_per_model):
        requests.append({
            "request_id": request_id,
            "model": "yolo",
            "input": image_path,
            "arrival_time": arrival_time
        })
        request_id += 1

    # DistilBERT requests
    for i in range(total_per_model):
        requests.append({
            "request_id": request_id,
            "model": "distilbert",
            "input": test_texts[i % len(test_texts)],
            "arrival_time": arrival_time
        })
        request_id += 1

    print("Workload generated successfully.")
    print("EfficientNet requests:", total_per_model)
    print("YOLO requests:", total_per_model)
    print("DistilBERT requests:", total_per_model)
    print("Total requests:", len(requests))

    return requests

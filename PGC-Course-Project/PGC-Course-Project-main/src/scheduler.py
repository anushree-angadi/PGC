
import time
import torch
from collections import deque


def synchronize_gpu(device):
    if device is not None and device.type == "cuda":
        torch.cuda.synchronize(device)


def execute_request(request, inference_function, device):
    """Execute one request and measure inference latency."""

    synchronize_gpu(device)
    start_time = time.perf_counter()

    result = inference_function(request)

    synchronize_gpu(device)
    end_time = time.perf_counter()

    return {
        "request_id": request["request_id"],
        "model": request["model"],
        "result": result,
        "waiting_time": start_time - request["arrival_time"],
        "inference_latency": end_time - start_time
    }


class FCFSScheduler:

    def __init__(self):
        self.queue = deque()
        self.results = []

    def add_request(self, request):
        self.queue.append(request)

    def run(self, inference_function, device=None):

        while self.queue:
            request = self.queue.popleft()

            record = execute_request(
                request, inference_function, device
            )

            self.results.append(record)

        return self.results


class RoundRobinScheduler:

    def __init__(self):
        self.queues = {}
        self.results = []

    def add_request(self, request):
        model_name = request["model"]

        if model_name not in self.queues:
            self.queues[model_name] = deque()

        self.queues[model_name].append(request)

    def run(self, inference_function, device=None):

        model_names = list(self.queues.keys())

        while any(self.queues[name] for name in model_names):

            for model_name in model_names:

                if self.queues[model_name]:
                    request = self.queues[model_name].popleft()

                    record = execute_request(
                        request, inference_function, device
                    )

                    self.results.append(record)

        return self.results


class FairScheduler:

    def __init__(self, weights=None):
        self.queues = {}
        self.weights = weights or {}
        self.results = []
        self.service_time = {}

    def add_request(self, request):
        model_name = request["model"]

        if model_name not in self.queues:
            self.queues[model_name] = deque()
            self.service_time[model_name] = 0.0

        self.queues[model_name].append(request)

    def run(self, inference_function, device=None):

        model_names = list(self.queues.keys())

        while any(self.queues[name] for name in model_names):

            active_models = [
                name for name in model_names
                if self.queues[name]
            ]

            # Select the model with the least normalized
            # accumulated inference service time.
            selected_model = min(
                active_models,
                key=lambda name: (
                    self.service_time[name]
                    / max(self.weights.get(name, 1), 0.000001)
                )
            )

            request = self.queues[selected_model].popleft()

            record = execute_request(
                request, inference_function, device
            )

            self.results.append(record)

            # Update the model's accumulated service time.
            self.service_time[selected_model] += (
                record["inference_latency"]
            )

        return self.results

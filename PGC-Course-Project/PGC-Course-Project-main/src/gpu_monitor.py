
import subprocess
import threading
import time


class GPUMonitor:

    def __init__(self, interval=0.1):
        self.interval = interval
        self.samples = []
        self.running = False
        self.thread = None

    def read_gpu_stats(self):

        try:
            output = subprocess.check_output(
                [
                    "nvidia-smi",
                    "--query-gpu=utilization.gpu,memory.used",
                    "--format=csv,noheader,nounits"
                ],
                text=True,
                stderr=subprocess.DEVNULL
            )

            line = output.strip().splitlines()[0]
            utilization, memory = line.split(",")

            return {
                "gpu_utilization": float(utilization.strip()),
                "gpu_memory_used": float(memory.strip())
            }

        except (
            subprocess.SubprocessError,
            FileNotFoundError,
            ValueError,
            IndexError
        ):
            return None

    def monitor_loop(self):

        while self.running:

            stats = self.read_gpu_stats()

            if stats is not None:
                self.samples.append(stats)

            time.sleep(self.interval)

    def start(self):

        self.samples = []
        self.running = True

        # Capture an initial sample
        stats = self.read_gpu_stats()

        if stats is not None:
            self.samples.append(stats)

        self.thread = threading.Thread(
            target=self.monitor_loop,
            daemon=True
        )

        self.thread.start()

    def stop(self):

        self.running = False

        if self.thread is not None:
            self.thread.join()

        if not self.samples:
            return {
                "average_gpu_utilization": None,
                "average_gpu_memory_used": None,
                "peak_gpu_memory_used": None
            }

        average_utilization = sum(
            sample["gpu_utilization"]
            for sample in self.samples
        ) / len(self.samples)

        average_memory = sum(
            sample["gpu_memory_used"]
            for sample in self.samples
        ) / len(self.samples)

        peak_memory = max(
            sample["gpu_memory_used"]
            for sample in self.samples
        )

        return {
            "average_gpu_utilization": average_utilization,
            "average_gpu_memory_used": average_memory,
            "peak_gpu_memory_used": peak_memory
        }

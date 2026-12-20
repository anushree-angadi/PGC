
import torch

print("PyTorch:", torch.__version__)
print("CUDA Available:", torch.cuda.is_available())

if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0))

    memory = torch.cuda.get_device_properties(0).total_memory / 1024**3
    print("GPU Memory:", round(memory, 2), "GB")
else:
    print("GPU not detected by PyTorch")

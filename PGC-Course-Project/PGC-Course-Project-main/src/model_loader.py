
import torch
import torchvision.models as models
from torchvision.models import EfficientNet_B0_Weights

from ultralytics import YOLO
from transformers import AutoTokenizer, AutoModelForSequenceClassification


def load_models():

    # Select GPU if available
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    print("\nInitializing GPU inference environment...")
    print("Selected device:", device)

    if device.type == "cuda":
        print("GPU:", torch.cuda.get_device_name(0))

    # 1. EfficientNet-B0
    print("\nLoading EfficientNet-B0...")

    efficientnet = models.efficientnet_b0(
        weights=EfficientNet_B0_Weights.DEFAULT
    )

    efficientnet = efficientnet.to(device)
    efficientnet.eval()

    print("EfficientNet-B0 loaded successfully.")

    # 2. YOLO11s
    print("\nLoading YOLO11s...")

    yolo = YOLO("yolo11s.pt")
    yolo.to(device)

    print("YOLO11s loaded successfully.")

    # 3. DistilBERT
    print("\nLoading DistilBERT...")

    bert_name = "distilbert/distilbert-base-uncased-finetuned-sst-2-english"

    tokenizer = AutoTokenizer.from_pretrained(bert_name)

    distilbert = AutoModelForSequenceClassification.from_pretrained(
        bert_name
    )

    distilbert = distilbert.to(device)
    distilbert.eval()

    print("DistilBERT loaded successfully.")

    # Return all loaded models
    loaded_models = {
        "efficientnet": efficientnet,
        "yolo": yolo,
        "distilbert": distilbert,
        "tokenizer": tokenizer,
        "device": device
    }

    print("\nAll three models are ready for inference.")

    return loaded_models


if __name__ == "__main__":
    loaded_models = load_models()

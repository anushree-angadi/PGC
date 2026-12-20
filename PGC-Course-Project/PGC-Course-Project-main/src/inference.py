
import torch
from PIL import Image
from torchvision.models import EfficientNet_B0_Weights


def run_efficientnet(model, image_path, device):
    """Image classification using EfficientNet-B0."""

    weights = EfficientNet_B0_Weights.DEFAULT
    transform = weights.transforms()

    image = Image.open(image_path).convert("RGB")
    image = transform(image).unsqueeze(0).to(device)

    with torch.inference_mode():
        outputs = model(image)
        probabilities = torch.softmax(outputs, dim=1)

    confidence, predicted_class = probabilities.max(dim=1)

    categories = weights.meta["categories"]

    return {
        "prediction": categories[predicted_class.item()],
        "confidence": confidence.item()
    }


def run_yolo(model, image_path):
    """Object detection using YOLO11s."""

    results = model.predict(
        source=image_path,
        verbose=False
    )

    detections = []

    for result in results:
        for box in result.boxes:
            class_id = int(box.cls.item())

            detections.append({
                "class": result.names[class_id],
                "confidence": float(box.conf.item()),
                "box": box.xyxy[0].tolist()
            })

    return detections


def run_distilbert(model, tokenizer, text, device):
    """Sentiment analysis using DistilBERT."""

    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=128
    )

    inputs = {
        key: value.to(device)
        for key, value in inputs.items()
    }

    with torch.inference_mode():
        outputs = model(**inputs)
        probabilities = torch.softmax(outputs.logits, dim=1)

    confidence, predicted_class = probabilities.max(dim=1)

    labels = {
        0: "NEGATIVE",
        1: "POSITIVE"
    }

    return {
        "sentiment": labels[predicted_class.item()],
        "confidence": confidence.item()
    }

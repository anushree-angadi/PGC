
import time

from model_loader import load_models
from inference import (
    run_efficientnet,
    run_yolo,
    run_distilbert
)


# Load all three models
models = load_models()

device = models["device"]


# Test image path
IMAGE_PATH = "datasets/test_image.jpg"


# Test 1: EfficientNet-B0
print("\n========== EfficientNet-B0 ==========")

start = time.perf_counter()

result = run_efficientnet(
    models["efficientnet"],
    IMAGE_PATH,
    device
)

print("Prediction:", result["prediction"])
print("Confidence:", round(result["confidence"], 4))
print("Latency:", round(time.perf_counter() - start, 4), "seconds")


# Test 2: YOLO11s
print("\n========== YOLO11s ==========")

start = time.perf_counter()

result = run_yolo(
    models["yolo"],
    IMAGE_PATH
)

print("Detected objects:", result)
print("Latency:", round(time.perf_counter() - start, 4), "seconds")


# Test 3: DistilBERT - Multiple Sentiment Predictions
print("\n========== DistilBERT SENTIMENT ANALYSIS ==========")

test_sentences = [
    "I absolutely love this product. It works perfectly!",
    "This is the worst experience I have ever had.",
    "The movie was amazing and I really enjoyed it.",
    "I am disappointed with the poor quality and service.",
    "The product is okay, nothing special."
]

for index, sentence in enumerate(test_sentences, start=1):

    start = time.perf_counter()

    result = run_distilbert(
        models["distilbert"],
        models["tokenizer"],
        sentence,
        device
    )

    latency = time.perf_counter() - start

    print(f"\nSentence {index}: {sentence}")
    print("Sentiment:", result["sentiment"])
    print("Confidence:", round(result["confidence"], 4))
    print("Latency:", round(latency, 4), "seconds")


print("\nAll inference tests completed.")


import torch
from pathlib import Path

from .model import CNN

# Use CPU for deployment
device = torch.device("cpu")

# Locate fine-tuned checkpoint
MODEL_PATH = (
    Path(__file__).resolve().parents[1]
    / "model"
    / "cnn_mnist_usps_finetuned.pth"
)

# Create CNN architecture
model = CNN().to(device)

# Load fine-tuned checkpoint
checkpoint = torch.load(
    MODEL_PATH,
    map_location=device,
    weights_only=True
)

# Restore fine-tuned weights
model.load_state_dict(checkpoint["model_state_dict"])

# Set inference mode
model.eval()

print("Fine-tuned CNN model loaded successfully!")
print("Device:", device)
print("Fine-tuning epochs:", checkpoint["fine_tuning_epochs"])
print("USPS validation accuracy:", checkpoint["usps_validation_accuracy"])
print("MNIST test accuracy:", checkpoint["mnist_test_accuracy"])

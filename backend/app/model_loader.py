
import torch
from pathlib import Path

from .model import CNN

# Use CPU for deployment
device = torch.device("cpu")

# Locate trained checkpoint
MODEL_PATH = (
    Path(__file__).resolve().parents[1]
    / "model"
    / "cnn_checkpoint.pth"
)

# Create CNN architecture
model = CNN().to(device)

# Load checkpoint
checkpoint = torch.load(
    MODEL_PATH,
    map_location=device,
    weights_only=True
)

# Restore trained weights
model.load_state_dict(checkpoint["model_state_dict"])

# Set inference mode
model.eval()

print("CNN model loaded successfully!")
print("Device:", device)
print("Saved epochs:", checkpoint["epochs"])
print("Test accuracy:", checkpoint["test_accuracy"])

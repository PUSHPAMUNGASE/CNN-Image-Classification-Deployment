
import torch

from .model_loader import model, device
from .preprocessing import preprocess_image


def predict_digit(image):

    # Convert image into CNN input format
    input_tensor = preprocess_image(image).to(device)

    # Disable gradient calculation
    with torch.no_grad():

        # Get model predictions
        outputs = model(input_tensor)

        # Convert logits into probabilities
        probabilities = torch.softmax(outputs, dim=1)

        # Find the predicted digit
        predicted_digit = torch.argmax(
            probabilities, dim=1
        ).item()

        # Calculate confidence
        confidence = (
            probabilities[0, predicted_digit].item() * 100
        )

    return {
        "predicted_digit": predicted_digit,
        "confidence": round(confidence, 2)
    }

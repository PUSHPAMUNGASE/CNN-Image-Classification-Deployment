
from PIL import Image
import numpy as np
import torch
from torchvision import transforms


def preprocess_image(image: Image.Image):

    # Convert image to grayscale
    img = image.convert("L")

    img_array = np.array(img)

    # Detect background using border pixels
    border_pixels = np.concatenate([
        img_array[0, :],
        img_array[-1, :],
        img_array[:, 0],
        img_array[:, -1]
    ])

    # Invert if background is white
    if border_pixels.mean() > 127:
        img_array = 255 - img_array

    img = Image.fromarray(img_array)

    # Detect digit boundaries
    bbox = img.point(
        lambda pixel: 255 if pixel > 30 else 0
    ).getbbox()

    if bbox is None:
        raise ValueError("No digit detected in the image.")

    # Crop digit
    cropped = img.crop(bbox)

    width, height = cropped.size

    # Resize while maintaining aspect ratio
    scale = 20 / max(width, height)

    new_width = max(1, int(width * scale))
    new_height = max(1, int(height * scale))

    resized = cropped.resize(
        (new_width, new_height),
        Image.Resampling.LANCZOS
    )

    # Create 28 × 28 black canvas
    canvas = Image.new("L", (28, 28), color=0)

    x = (28 - new_width) // 2
    y = (28 - new_height) // 2

    canvas.paste(resized, (x, y))

    # Convert image to tensor
    tensor = transforms.ToTensor()(canvas)

    # Add batch dimension
    tensor = tensor.unsqueeze(0)

    return tensor

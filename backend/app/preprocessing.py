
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
from PIL import Image
import numpy as np
import torch
import torch.nn.functional as F
from torchvision import transforms


def preprocess_image(image: Image.Image):

    # Step 1: Convert uploaded image to grayscale
    img = image.convert("L")
    img_array = np.array(img)

    # Step 2: Detect background using border pixels
    border_pixels = np.concatenate([
        img_array[0, :],
        img_array[-1, :],
        img_array[:, 0],
        img_array[:, -1]
    ])

    # Invert image if background is white
    if border_pixels.mean() > 127:
        img_array = 255 - img_array

    # Step 3: Convert image into PyTorch tensor
    img = Image.fromarray(img_array)
    image_tensor = transforms.ToTensor()(img)

    # Step 4: Detect digit boundaries
    mask = image_tensor.squeeze(0) > 0.1

    if not mask.any():
        raise ValueError("No digit detected in the image.")

    coordinates = torch.nonzero(mask)

    y_min, x_min = coordinates.min(dim=0).values
    y_max, x_max = coordinates.max(dim=0).values

    # Step 5: Crop the digit
    cropped = image_tensor[
        :,
        y_min:y_max + 1,
        x_min:x_max + 1
    ]

    height, width = cropped.shape[1:]

    # Step 6: Resize while maintaining aspect ratio
    target_size = 20

    scale = target_size / max(height, width)

    new_height = max(1, round(height * scale))
    new_width = max(1, round(width * scale))

    resized = F.interpolate(
        cropped.unsqueeze(0),
        size=(new_height, new_width),
        mode="bilinear",
        align_corners=False
    ).squeeze(0)

    # Step 7: Place digit in the centre of 28x28 canvas
    canvas = torch.zeros((1, 28, 28))

    top = (28 - new_height) // 2
    left = (28 - new_width) // 2

    canvas[
        :,
        top:top + new_height,
        left:left + new_width
    ] = resized

    # Step 8: Add batch dimension
    input_tensor = canvas.unsqueeze(0)

    return input_tensor


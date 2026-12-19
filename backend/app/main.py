
from fastapi import FastAPI, File, UploadFile, HTTPException
from PIL import Image
from io import BytesIO
from fastapi.middleware.cors import CORSMiddleware

from .predictor import predict_digit

app = FastAPI(
    title="CNN Handwritten Digit Recognition API",
    description="Recognizes handwritten digits from uploaded images.",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://cnn-image-classification-deployment.vercel.app"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "message": "CNN Digit Recognition API is running!"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "model": "CNN",
        "device": "CPU"
    }


@app.post("/predict")
async def predict(file: UploadFile = File(...)):

    # Validate image type
    if file.content_type not in [
        "image/png",
        "image/jpeg",
        "image/jpg"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Only PNG and JPG images are supported."
        )

    try:
        # Read uploaded image
        contents = await file.read()

        # Convert bytes into PIL image
        image = Image.open(BytesIO(contents))

        # Get prediction
        result = predict_digit(image)

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to process this image."
        )

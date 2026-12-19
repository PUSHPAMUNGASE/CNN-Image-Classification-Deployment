
import { useEffect, useRef, useState } from "react";
import "./App.css";

function App() {
  const canvasRef = useRef(null);
  const drawingRef = useRef(false);

  const [mode, setMode] = useState("draw");
  const [image, setImage] = useState(null);
  const [imagePreview, setImagePreview] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Initialize canvas with a black background
  useEffect(() => {
    const canvas = canvasRef.current;
    const ctx = canvas.getContext("2d");

    ctx.fillStyle = "black";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
  }, []);

  // Create uploaded image preview
  useEffect(() => {
    if (!image) {
      setImagePreview("");
      return;
    }

    const url = URL.createObjectURL(image);
    setImagePreview(url);

    return () => URL.revokeObjectURL(url);
  }, [image]);

  const getCanvasPosition = (event) => {
    const canvas = canvasRef.current;
    const rect = canvas.getBoundingClientRect();

    return {
      x: (event.clientX - rect.left) * (canvas.width / rect.width),
      y: (event.clientY - rect.top) * (canvas.height / rect.height),
    };
  };

  const startDrawing = (event) => {
    if (mode !== "draw") return;

    const canvas = canvasRef.current;
    const ctx = canvas.getContext("2d");
    const { x, y } = getCanvasPosition(event);

    drawingRef.current = true;
    canvas.setPointerCapture(event.pointerId);

    ctx.beginPath();
    ctx.moveTo(x, y);
  };

  const draw = (event) => {
    if (!drawingRef.current) return;

    const canvas = canvasRef.current;
    const ctx = canvas.getContext("2d");
    const { x, y } = getCanvasPosition(event);

    ctx.lineWidth = 18;
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.strokeStyle = "white";

    ctx.lineTo(x, y);
    ctx.stroke();

    setResult(null);
  };

  const stopDrawing = () => {
    drawingRef.current = false;
  };

  const clearCanvas = () => {
    const canvas = canvasRef.current;
    const ctx = canvas.getContext("2d");

    ctx.fillStyle = "black";
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    setResult(null);
    setError("");
    setImage(null);
  };

  const handleImageUpload = (event) => {
    const file = event.target.files[0];

    if (!file) return;

    if (!["image/png", "image/jpeg"].includes(file.type)) {
      setError("Please upload a PNG or JPG image.");
      event.target.value = "";
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      setError("Image size must be less than 5 MB.");
      event.target.value = "";
      return;
    }

    setImage(file);
    setResult(null);
    setError("");
  };

  const handlePredict = async () => {
    setLoading(true);
    setError("");
    setResult(null);

    try {
      let file;

      if (mode === "upload") {
        if (!image) {
          throw new Error("Please upload an image first.");
        }

        file = image;
      } else {
        file = await new Promise((resolve) => {
          canvasRef.current.toBlob(resolve, "image/png");
        });

        if (!file) {
          throw new Error("Unable to capture your drawing.");
        }
      }

      const formData = new FormData();
      formData.append("file", file, "digit.png");

      const response = await fetch(
        "https://cnn-backend-o7es.onrender.com/predict",
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Prediction failed.");
      }

      setResult(data);
    } catch (err) {
      setError(err.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="header">
        <div className="brand">
          <span className="brand-icon">AI</span>
          <span>Digit<span className="brand-highlight">Vision</span></span>
        </div>
        <span className="model-status">
          <span className="status-dot"></span>
          CNN Model Active
        </span>
      </header>

      <main className="main-content">
        <section className="hero">
          <span className="eyebrow">MACHINE LEARNING PROJECT</span>
          <h1>Handwritten Digit Recognition</h1>
          <p>
            Draw a digit or upload an image. Our trained CNN model
            will recognize it instantly.
          </p>
        </section>

        <section className="workspace">
          <div className="input-card">
            <div className="card-heading">
              <div>
                <span className="step-label">STEP 01</span>
                <h2>Provide your digit</h2>
              </div>
            </div>

            <div className="tabs">
              <button
                className={mode === "draw" ? "tab active" : "tab"}
                onClick={() => {
                  setMode("draw");
                  setResult(null);
                  setError("");
                }}
              >
                Draw Digit
              </button>

              <button
                className={mode === "upload" ? "tab active" : "tab"}
                onClick={() => {
                  setMode("upload");
                  setResult(null);
                  setError("");
                }}
              >
                Upload Image
              </button>
            </div>

            {mode === "draw" ? (
              <div className="draw-panel">
                <div className="canvas-wrapper">
                  <canvas
                    ref={canvasRef}
                    width={280}
                    height={280}
                    className="drawing-canvas"
                    onPointerDown={startDrawing}
                    onPointerMove={draw}
                    onPointerUp={stopDrawing}
                    onPointerCancel={stopDrawing}
                    onPointerLeave={stopDrawing}
                  />
                  <span className="canvas-hint">
                    Draw here
                  </span>
                </div>

                <p className="helper-text">
                  Use your mouse or touch screen to draw a digit from 0 to 9.
                </p>

                <button className="secondary-button" onClick={clearCanvas}>
                  Clear Canvas
                </button>
              </div>
            ) : (
              <div className="upload-panel">
                <label className="upload-box">
                  <span className="upload-icon">↑</span>
                  <strong>Choose an image</strong>
                  <span>PNG or JPG · Maximum 5 MB</span>
                  <input
                    type="file"
                    accept="image/png,image/jpeg"
                    onChange={handleImageUpload}
                  />
                </label>

                {imagePreview && (
                  <div className="image-preview">
                    <img src={imagePreview} alt="Uploaded digit preview" />
                    <p>{image.name}</p>
                    <button
                      className="secondary-button"
                      onClick={() => setImage(null)}
                    >
                      Remove Image
                    </button>
                  </div>
                )}
              </div>
            )}

            <button
              className="predict-button"
              onClick={handlePredict}
              disabled={loading || (mode === "upload" && !image)}
            >
              {loading ? "Analyzing..." : "Recognize Digit"}
              <span>→</span>
            </button>

            {error && <p className="error-message">{error}</p>}
          </div>

          <div className="result-card">
            <span className="step-label">STEP 02</span>
            <h2>Prediction Result</h2>

            {loading ? (
              <div className="empty-result">
                <div className="loader"></div>
                <p>Analyzing your digit...</p>
              </div>
            ) : result ? (
              <div className="prediction">
                <span className="prediction-label">RECOGNIZED DIGIT</span>
                <div className="predicted-digit">
                  {result.predicted_digit}
                </div>
                <div className="confidence">
                  <div className="confidence-heading">
                    <span>Model confidence</span>
                    <strong>{result.confidence}%</strong>
                  </div>
                  <div className="progress-track">
                    <div
                      className="progress-fill"
                      style={{ width: `${result.confidence}%` }}
                    ></div>
                  </div>
                </div>
                <p className="success-message">
                  Digit recognized successfully!
                </p>
              </div>
            ) : (
              <div className="empty-result">
                <div className="result-placeholder">?</div>
                <h3>Waiting for input</h3>
                <p>Your prediction will appear here.</p>
              </div>
            )}
          </div>
        </section>

        <footer className="footer">
          <span>Powered by PyTorch & FastAPI</span>
          <span>Trained CNN · MNIST Dataset</span>
        </footer>
      </main>
    </div>
  );
}

export default App;

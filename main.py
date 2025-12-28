from fastapi import FastAPI, File, UploadFile
from fastapi.responses import HTMLResponse, StreamingResponse
import torch
import numpy as np
from PIL import Image
import io
import torchvision.transforms as transforms

# Import your AI Brain structure
from step4_model_architecture import GeoTemporalFusionNet

app = FastAPI()

# --- LOAD THE MODEL ---
DEVICE = "cpu" # Safer for web server
model = GeoTemporalFusionNet()
# Load the weights you trained in Step 5
model.load_state_dict(torch.load("geo_temporal_model.pth", map_location=DEVICE))
model.eval()

# Helper to process image
def transform_image(image_bytes):
    transform = transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.ToTensor()
    ])
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    return transform(image).unsqueeze(0) # Add batch dimension

@app.get("/", response_class=HTMLResponse)
def home():
    # Simple HTML Interface
    return """
    <html>
        <head>
            <title>Geo-Temporal Fusion AI</title>
            <style>
                body { font-family: sans-serif; text-align: center; padding: 50px; background: #f0f2f5; }
                h1 { color: #d35400; }
                .box { background: white; padding: 20px; border-radius: 10px; display: inline-block; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
                input { margin: 10px; }
                button { background: #d35400; color: white; border: none; padding: 10px 20px; cursor: pointer; font-size: 16px; border-radius: 5px; }
                button:hover { background: #e67e22; }
            </style>
        </head>
        <body>
            <div class="box">
                <h1>🔥 Wildfire Risk Predictor</h1>
                <p>Upload a Satellite Image to detect fire spread risk.</p>
                <form action="/predict" method="post" enctype="multipart/form-data">
                    <input type="file" name="file" accept="image/*" required>
                    <br>
                    <button type="submit">Analyze Risk</button>
                </form>
            </div>
        </body>
    </html>
    """

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    # 1. Read Image
    image_bytes = await file.read()
    input_tensor = transform_image(image_bytes)
    
    # 2. Fake Weather (For Demo purposes, we assume average wind)
    # In a real deployed app, you'd fetch live weather from API here
    dummy_weather = torch.zeros((1, 24, 4)) 
    
    # 3. Predict
    with torch.no_grad():
        output = model(input_tensor, dummy_weather)
        prediction = torch.sigmoid(output).squeeze().numpy()
    
    # 4. Convert Prediction to a Red Heatmap Image
    # Normalize to 0-255
    pred_img = (prediction * 255).astype(np.uint8)
    # Colorize: Make it Red!
    colored_img = Image.fromarray(pred_img, mode="L")
    colored_img = colored_img.convert("RGB")
    
    # Make high risk areas RED
    pixels = colored_img.load()
    for i in range(colored_img.size[0]):
        for j in range(colored_img.size[1]):
            val = pred_img[j, i] # Intensity
            pixels[i, j] = (val, 0, 0) # Red channel only

    # 5. Return Image
    img_byte_arr = io.BytesIO()
    colored_img.save(img_byte_arr, format='PNG')
    img_byte_arr.seek(0)
    
    return StreamingResponse(img_byte_arr, media_type="image/png")
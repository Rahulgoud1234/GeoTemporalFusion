# Geo-Temporal Fusion: Wildfire Risk Prediction AI

A deep learning system that combines **satellite imagery** and **weather data** to predict wildfire spread and risk zones. Uses PyTorch, FastAPI, and public APIs to build an end-to-end wildfire detection pipeline.

---

## 📋 Project Structure

```
GeoTemporalFusion/
├── main.py                      # FastAPI web interface for predictions
├── config.py                    # Centralized configuration & paths
├── step1_bypass.py              # Generate sample fire data (demo mode)
├── step1_get_fires.py           # Download fire coordinates from NASA FIRMS API
├── step2_get_images.py          # Download satellite images from tile server
├── step3_process_data.py        # Fetch weather data & create training masks
├── step4_model_architecture.py  # Deep learning model definition
├── step5_train.py               # Training loop
├── step6_visualize.py           # Visualize predictions
├── requirements.txt             # Python dependencies
├── .gitignore                   # Git ignore rules
├── geo_temporal_model.pth       # Pre-trained model weights
└── data/
    ├── raw/
    │   ├── fire_locations.csv   # Fire coordinates
    │   └── images/              # Satellite images
    └── processed/
        ├── weather/             # Weather time-series (24 hours)
        └── masks/               # Ground truth fire masks
```

---

## 🚀 Quick Start

### 1. **Install Dependencies**

```bash
python -m venv venv
venv\Scripts\activate  # Windows
# or: source venv/bin/activate  # Linux/Mac

pip install -r requirements.txt
```

### 2. **Run the Demo (No API Keys Needed)**

```bash
# Generate sample fire locations
python step1_bypass.py

# Download satellite images (ArcGIS public tiles)
python step2_get_images.py

# Process weather data
python step3_process_data.py

# Train the model
python step5_train.py

# Visualize predictions
python step6_visualize.py
```

### 3. **Launch the Web Interface**

```bash
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Visit: **http://localhost:8000**

Upload a satellite image to get fire risk predictions!

---

## 📡 Full Data Pipeline

### Step 1: Get Fire Data
- **Option A (Demo)**: `python step1_bypass.py` - Uses hardcoded fire locations
- **Option B (Real)**: `python step1_get_fires.py` - Requires NASA FIRMS API key
  - Get free key: https://firms.modaps.eosdis.nasa.gov/api/map_key/
  - Downloads recent fire detections from VIIRS satellite

### Step 2: Download Satellite Images
```bash
python step2_get_images.py
```
- Downloads 256×256 satellite tiles from ArcGIS World Imagery
- Free, no API key required
- ~4 meters/pixel resolution at zoom level 15

### Step 3: Process Weather Data
```bash
python step3_process_data.py
```
- Fetches hourly weather for 24 hours using Open-Meteo API
- Captures: Temperature, Humidity, Wind Speed, Wind Direction
- Generates synthetic fire masks for training

### Step 4: Model Architecture
See [step4_model_architecture.py](step4_model_architecture.py) for the fusion network:
- **Vision Encoder**: U-Net style CNN for satellite image analysis
- **Temporal Encoder**: LSTM for weather time-series analysis
- **Fusion Layer**: Combines spatial and temporal features
- **Decoder**: Generates pixel-level fire risk map

### Step 5: Train the Model
```bash
python step5_train.py
```
- Trains on your processed data
- Saves weights to `geo_temporal_model.pth`
- Uses BCEWithLogitsLoss for binary fire/no-fire classification

### Step 6: Visualize Results
```bash
python step6_visualize.py
```
- Loads trained model
- Shows: Input Image | Ground Truth | AI Prediction
- Color map: Blue (Safe) → Red (High Risk)

---

## 🧠 Model Architecture

```
Satellite Image (256×256×3)          Weather Data (24h×4 features)
        ↓                                     ↓
   [U-Net Encoder]                    [LSTM Encoder]
        ↓                                     ↓
  Spatial Features (32×32×512)        Weather Context (128)
        ↓                                     ↓
   [Concatenate] ←──────────────────────────┘
        ↓
  [Fusion Bottleneck]
        ↓
   [U-Net Decoder]
        ↓
  Fire Risk Map (256×256×1)
```

---

## 🔧 Configuration

All settings are in [config.py](config.py):

```python
DEVICE = 'cuda' or 'cpu'           # GPU or CPU
BATCH_SIZE = 2                      # Training batch size
LEARNING_RATE = 0.001               # Adam optimizer LR
EPOCHS = 10                         # Training epochs
IMAGE_SIZE = (256, 256)             # Input resolution
WEATHER_TIME_STEPS = 24             # Hours of weather data
```

Modify as needed for your hardware and dataset.

---

## 💾 API Usage

### Upload & Predict

**Endpoint**: `POST /predict`

```bash
curl -X POST "http://localhost:8000/predict" \
  -F "file=@satellite_image.jpg"
```

**Response**: PNG image with fire risk heatmap (Red = High Risk)

---

## 📊 Expected Output

When you run `step6_visualize.py`, you'll see:

| Satellite Image | Ground Truth | AI Prediction |
|---|---|---|
| Raw satellite tile | Fire location (white blob) | Risk heatmap (red = high risk) |

---

## ⚙️ Requirements

- **Python 3.8+**
- **PyTorch 2.0+** (CPU or CUDA)
- **FastAPI** & **Uvicorn** for web interface
- **Pandas**, **NumPy** for data processing
- **Pillow** for image handling
- **Requests** for API calls
- **Matplotlib** for visualization

All packages listed in [requirements.txt](requirements.txt)

---

## 🗂️ Directory Structure After First Run

```
data/
├── raw/
│   ├── fire_locations.csv
│   └── images/
│       ├── fire_0_39.81_-121.44.jpg
│       ├── fire_1_39.82_-121.45.jpg
│       └── ...
└── processed/
    ├── weather/
    │   ├── weather_0.npy
    │   ├── weather_1.npy
    │   └── ...
    └── masks/
        ├── fire_0_39.81_-121.44_mask.png
        ├── fire_1_39.82_-121.45_mask.png
        └── ...
```

---

## 🐛 Troubleshooting

### **"Cannot find fire_locations.csv"**
→ Run `python step1_bypass.py` first to generate sample data

### **"No satellite images found"**
→ Run `python step2_get_images.py` to download images

### **"Weather data missing"**
→ Run `python step3_process_data.py` - it will create synthetic data

### **"Model weights not found"**
→ Train the model: `python step5_train.py`

### **CUDA out of memory**
→ Reduce `BATCH_SIZE` in [config.py](config.py)

### **Connection errors downloading data**
→ Check internet connection, APIs may have rate limits

---

## 📚 Learning Resources

- **PyTorch**: https://pytorch.org
- **U-Net**: https://arxiv.org/abs/1505.04597
- **LSTM**: https://colah.github.io/posts/2015-08-Understanding-LSTMs/
- **FastAPI**: https://fastapi.tiangolo.com
- **NASA FIRMS**: https://firms.modaps.eosdis.nasa.gov
- **Open-Meteo**: https://open-meteo.com

---

## 🔓 License

Open source. Use freely for educational and research purposes.

---

## 📝 Notes

- **Synthetic Masks**: Currently generates random fire circles. In production, use actual burn scar data.
- **Weather Data**: Uses free Open-Meteo API (no key required)
- **Satellite Data**: Uses free ArcGIS tiles (no key required)
- **GPU Support**: Automatically uses CUDA if available, falls back to CPU

---

## 🎯 Future Improvements

- [ ] Use real fire perimeter data (Sentinel-2, Landsat)
- [ ] Multi-scale attention mechanisms
- [ ] Temporal convolutions (Conv3D)
- [ ] Transfer learning from pre-trained models
- [ ] Real-time fire tracking and alerts
- [ ] Cloud cover handling
- [ ] Ensemble predictions

---

**Happy wildfire prediction! 🔥🌍**

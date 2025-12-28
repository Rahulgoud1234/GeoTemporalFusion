"""
QUICK START GUIDE - Geo-Temporal Fusion Project
Run these commands in order to get the project running
"""

# ============================================
# STEP 0: INSTALL & SETUP (First time only)
# ============================================

"""
# Open PowerShell in the project folder and run:
cd "c:\Users\Dell\OneDrive\Desktop\rama krishna-mroads\GeoTemporalFusion"
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
python setup.py
"""

# ============================================
# STEP 1: GENERATE SAMPLE DATA (No API keys)
# ============================================

"""
python step1_bypass.py

Output:
  ✓ Creates: data/raw/fire_locations.csv (15 sample fire locations)
  ✓ Time: ~1 second
  ✓ Next: Run step 2
"""

# ============================================
# STEP 2: DOWNLOAD SATELLITE IMAGES
# ============================================

"""
python step2_get_images.py

Output:
  ✓ Creates: data/raw/images/*.jpg (one image per fire location)
  ✓ Source: ArcGIS World Imagery (free, no key required)
  ✓ Resolution: 256×256 pixels (~4 meters/pixel)
  ✓ Time: ~5 minutes
  ✓ Next: Run step 3
"""

# ============================================
# STEP 3: PROCESS WEATHER DATA & MASKS
# ============================================

"""
python step3_process_data.py

Output:
  ✓ Creates: data/processed/weather/*.npy (24-hour weather time series)
  ✓ Creates: data/processed/masks/*.png (fire ground truth)
  ✓ Source: Open-Meteo API (free, no key required)
  ✓ Time: ~10 minutes
  ✓ Next: Run step 5
"""

# ============================================
# STEP 4: SKIP (For reference only)
# ============================================

"""
step4_model_architecture.py
  - This is imported by other scripts
  - Do NOT run directly
  - Contains: GeoTemporalFusionNet class definition
"""

# ============================================
# STEP 5: TRAIN THE MODEL
# ============================================

"""
python step5_train.py

Output:
  ✓ Creates: geo_temporal_model.pth (trained model weights)
  ✓ Training: Shows loss at each epoch
  ✓ Time: 30-60 minutes (depends on GPU)
  ✓ Device: Automatically uses GPU if available, else CPU
  ✓ Next: Run step 6 or main.py
"""

# ============================================
# STEP 6: VISUALIZE PREDICTIONS (Optional)
# ============================================

"""
python step6_visualize.py

Output:
  ✓ Displays: 3-panel matplotlib window
  ✓ Panel 1: Original satellite image
  ✓ Panel 2: Ground truth fire mask
  ✓ Panel 3: AI prediction (red = high risk)
  ✓ Time: ~5 seconds
"""

# ============================================
# FINAL: RUN WEB INTERFACE
# ============================================

"""
uvicorn main:app --reload

Output:
  ✓ Starts: FastAPI server on http://localhost:8000
  ✓ Upload: Any satellite image
  ✓ Get: Fire risk heatmap
  ✓ View: Open browser to http://localhost:8000
  ✓ Stop: Press Ctrl+C
"""

# ============================================
# TROUBLESHOOTING QUICK FIX
# ============================================

FIXES = {
    "ModuleNotFoundError: No module named 'torch'": 
        "→ pip install -r requirements.txt",
    
    "FileNotFoundError: fire_locations.csv":
        "→ python step1_bypass.py",
    
    "FileNotFoundError: *.jpg not found":
        "→ python step2_get_images.py",
    
    "FileNotFoundError: weather_*.npy":
        "→ python step3_process_data.py",
    
    "FileNotFoundError: geo_temporal_model.pth":
        "→ python step5_train.py",
    
    "CUDA out of memory":
        "→ Edit config.py: BATCH_SIZE = 1",
    
    "Connection refused on localhost:8000":
        "→ Make sure 'uvicorn main:app --reload' is running"
}

# ============================================
# SYSTEM REQUIREMENTS
# ============================================

REQUIREMENTS = """
Hardware:
  ✓ Minimum: CPU only, 8GB RAM
  ✓ Recommended: GPU (NVIDIA CUDA), 16GB RAM

Software:
  ✓ Python 3.8+
  ✓ pip (Python package manager)
  ✓ All packages in requirements.txt

Internet:
  ✓ Required for first-time data collection
  ✓ APIs: Open-Meteo (free), ArcGIS (free), optionally NASA FIRMS (free)
"""

# ============================================
# FILE LOCATIONS REFERENCE
# ============================================

FILES = """
Project Root:
  c:\Users\Dell\OneDrive\Desktop\rama krishna-mroads\GeoTemporalFusion

Key Files:
  main.py                      → FastAPI web interface
  config.py                    → All settings (edit here)
  step*.py                     → Pipeline scripts
  geo_temporal_model.pth       → Trained model (auto-generated)
  requirements.txt             → Dependencies

Data Folders:
  data/raw/                    → Original downloads
    ├── fire_locations.csv     → Fire coordinates
    └── images/                → Satellite images
  
  data/processed/              → Processed data
    ├── weather/               → Weather time-series
    └── masks/                 → Fire ground truth
"""

# ============================================
# NEXT STEPS AFTER TRAINING
# ============================================

NEXT_STEPS = """
After you train the model (step5_train.py), you can:

1. Visualize Results:
   python step6_visualize.py
   
2. Launch Web Interface:
   uvicorn main:app --reload
   
3. Improve Model:
   - Modify EPOCHS, BATCH_SIZE, LEARNING_RATE in config.py
   - Add more training data
   - Adjust model architecture in step4_model_architecture.py
   
4. Use Real Data:
   - Get NASA FIRMS API key (free)
   - Run step1_get_fires.py instead of step1_bypass.py
   - Repeat steps 2-5

5. Deploy Model:
   - Deploy FastAPI with uvicorn
   - Create Docker container
   - Deploy to cloud (AWS, GCP, Azure)
"""

if __name__ == "__main__":
    import os
    print("=" * 70)
    print("GEO-TEMPORAL FUSION - QUICK START GUIDE")
    print("=" * 70)
    print(REQUIREMENTS)
    print("\n" + "=" * 70)
    print("QUICK START COMMAND SEQUENCE:")
    print("=" * 70)
    print("""
1. python step1_bypass.py
2. python step2_get_images.py
3. python step3_process_data.py
4. python step5_train.py
5. uvicorn main:app --reload
    """)
    print("=" * 70)
    print("Open browser to: http://localhost:8000")
    print("=" * 70)

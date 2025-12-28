"""
FINAL DATA VALIDATION - Ready for Training
Ensures all 10,000 samples have at least minimum required files
(Extra files are OK - they'll be used as backups)
"""

import os
import pandas as pd

# Configuration
CSV_PATH = os.path.join("data", "raw", "fire_locations.csv")
IMG_DIR = os.path.join("data", "raw", "images")
WEATHER_DIR = os.path.join("data", "processed", "weather")
MASK_DIR = os.path.join("data", "processed", "masks")
REQUIRED_SAMPLES = 10000

print("\n" + "="*70)
print("📋 FINAL DATA VALIDATION FOR TRAINING")
print("="*70)

# Check CSV
if not os.path.exists(CSV_PATH):
    print("❌ fire_locations.csv NOT FOUND!")
    exit(1)

df = pd.read_csv(CSV_PATH)
csv_count = len(df)
print(f"\n✓ Fire locations CSV: {csv_count:,} samples", end="")
print(" ✅" if csv_count >= REQUIRED_SAMPLES else " ⚠️ LOW!")

# Check images
if os.path.exists(IMG_DIR):
    image_files = len([f for f in os.listdir(IMG_DIR) if f.endswith(('.jpg', '.png'))])
else:
    image_files = 0
print(f"✓ Satellite images: {image_files:,}/{REQUIRED_SAMPLES:,}", end="")
print(" ✅" if image_files >= REQUIRED_SAMPLES else " ⚠️ LOW!")

# Check weather
if os.path.exists(WEATHER_DIR):
    weather_files = len([f for f in os.listdir(WEATHER_DIR) if f.endswith('.npy')])
else:
    weather_files = 0
print(f"✓ Weather files: {weather_files:,}/{REQUIRED_SAMPLES:,}", end="")
print(" ✅" if weather_files >= REQUIRED_SAMPLES else " ⚠️ LOW!")

# Check masks
if os.path.exists(MASK_DIR):
    mask_files = len([f for f in os.listdir(MASK_DIR) if f.endswith('.png')])
else:
    mask_files = 0
print(f"✓ Fire masks: {mask_files:,}/{REQUIRED_SAMPLES:,}", end="")
print(" ✅" if mask_files >= REQUIRED_SAMPLES else " ⚠️ LOW!")

print("\n" + "="*70)

# Final verdict
all_ok = (
    csv_count >= REQUIRED_SAMPLES and
    image_files >= REQUIRED_SAMPLES and
    weather_files >= REQUIRED_SAMPLES and
    mask_files >= REQUIRED_SAMPLES
)

if all_ok:
    print("✅ ALL DATA COMPLETE! Ready for training.")
    print("="*70)
    print("\n🚀 Next step: python step5_train.py")
    print("\n   This will start training on:")
    print(f"   - {REQUIRED_SAMPLES:,} satellite images")
    print(f"   - {REQUIRED_SAMPLES:,} weather time-series (24 hours each)")
    print(f"   - {REQUIRED_SAMPLES:,} fire risk masks")
    print(f"   - 50 epochs with batch size 8")
    print(f"   - Estimated time: 4 hours (CPU) or 30-45 min (GPU)")
    print("="*70 + "\n")
else:
    print("❌ DATA INCOMPLETE!")
    print("="*70)
    if csv_count < REQUIRED_SAMPLES:
        print(f"   ⚠️  CSV: {csv_count} < {REQUIRED_SAMPLES}")
    if image_files < REQUIRED_SAMPLES:
        print(f"   ⚠️  Images: {image_files} < {REQUIRED_SAMPLES}")
    if weather_files < REQUIRED_SAMPLES:
        print(f"   ⚠️  Weather: {weather_files} < {REQUIRED_SAMPLES}")
    if mask_files < REQUIRED_SAMPLES:
        print(f"   ⚠️  Masks: {mask_files} < {REQUIRED_SAMPLES}")
    print("="*70 + "\n")
    exit(1)

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torch.cuda.amp import autocast, GradScaler
import torchvision.transforms as transforms
import pandas as pd
import numpy as np
from PIL import Image
import os
import time
import sys

# Import the model you built in Step 4
from step4_model_architecture import GeoTemporalFusionNet

# --- CONFIGURATION - OPTIMIZED FOR 50 EPOCHS IN 1-2 HOURS ---
# Hyperparameters (Settings for the training)
BATCH_SIZE = 8        # Balanced for CPU/GPU (8 = good memory balance)
LEARNING_RATE = 0.002 # Slightly higher for faster convergence
EPOCHS = 50           # UPDATED: 50 epochs for accuracy
DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
USE_MIXED_PRECISION = torch.cuda.is_available()  # Enable for CUDA
NUM_WORKERS = 0       # CPU training: use 0 to avoid multiprocessing overhead
PIN_MEMORY = False    # Not needed for CPU

print("TRAINING CONFIG:")
print(f"   Device: {DEVICE}")
print(f"   Batch Size: {BATCH_SIZE}")
print(f"   Epochs: {EPOCHS}")
print(f"   Mixed Precision: {USE_MIXED_PRECISION}")
print(f"   Samples: 10,000 (DATASET SIZE)")
print(f"   Expected Time: ~1.5-2 hours on CPU, <30min on GPU")
print()

# File Paths
CSV_PATH = os.path.join("data", "raw", "fire_locations.csv")
IMG_DIR = os.path.join("data", "raw", "images")
WEATHER_DIR = os.path.join("data", "processed", "weather")
MASK_DIR = os.path.join("data", "processed", "masks")
MODEL_SAVE_PATH = "geo_temporal_model.pth"

# --- 1. THE DATASET BUILDER ---
# This class organizes your files so PyTorch can read them
class WildfireDataset(Dataset):
    def __init__(self, csv_file):
        self.data = pd.read_csv(csv_file)
        self.img_transform = transforms.Compose([
            transforms.Resize((256, 256)),  # Keep at 256x256 for model
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406],
                               std=[0.229, 0.224, 0.225])
        ])
        # Separate transform for masks (no normalization, single channel)
        self.mask_transform = transforms.Compose([
            transforms.Resize((256, 256)),
            transforms.ToTensor()
        ])

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        # Get file info from CSV row
        row = self.data.iloc[idx]
        lat, lon = row['latitude'], row['longitude']
        
        # 1. Load Satellite Image
        img_name = f"fire_{idx}_{lat}_{lon}.jpg"
        img_path = os.path.join(IMG_DIR, img_name)
        try:
            image = Image.open(img_path).convert("RGB")
            image = self.img_transform(image)
        except FileNotFoundError:
            print(f"⚠️  Missing image: {img_name}")
            # Create placeholder image
            image = torch.zeros((3, 256, 256))

        # 2. Load Weather Data (Time Series)
        weather_name = f"weather_{idx}.npy"
        weather_path = os.path.join(WEATHER_DIR, weather_name)
        if os.path.exists(weather_path):
            weather = np.load(weather_path).astype(np.float32)
        else:
            # If missing, use zeros (failsafe)
            weather = np.zeros((24, 4), dtype=np.float32)
        weather = torch.tensor(weather)

        # 3. Load Ground Truth Mask (The Answer)
        mask_name = f"fire_{idx}_{lat}_{lon}_mask.png"
        mask_path = os.path.join(MASK_DIR, mask_name)
        try:
            mask = Image.open(mask_path).convert("L") # L = Grayscale
            mask = self.mask_transform(mask)
        except FileNotFoundError:
            print(f"⚠️  Missing mask: {mask_name}")
            # Create placeholder mask (black)
            mask = torch.zeros((1, 256, 256))
        
        # Binarize mask (Make sure it is strictly 0 or 1)
        mask = (mask > 0.5).float()

        return image, weather, mask

# --- 2. THE TRAINING LOOP ---
def train_model():
    print(f"\n[STARTING TRAINING ON: {str(DEVICE).upper()}]")
    print(f"   Time: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    start_total_time = time.time()
    
    # A. Prepare Data
    dataset = WildfireDataset(CSV_PATH)
    dataloader = DataLoader(
        dataset, 
        batch_size=BATCH_SIZE, 
        shuffle=True,
        num_workers=NUM_WORKERS,
        pin_memory=PIN_MEMORY
    )
    print(f"[LOADED {len(dataset)} samples from dataset]")
    print(f"[{len(dataloader)} batches with size {BATCH_SIZE}]")

    # B. Prepare Model
    model = GeoTemporalFusionNet().to(DEVICE)
    
    # SPEED OPTIMIZATION: Enable gradient checkpointing if available
    if hasattr(model, 'gradient_checkpointing_enable'):
        model.gradient_checkpointing_enable()
    
    # C. Optimizer & Loss Function
    optimizer = optim.Adam(model.parameters(), lr=LEARNING_RATE)
    criterion = nn.BCEWithLogitsLoss()
    
    # Mixed Precision Scaler (CRITICAL FOR GPU SPEED)
    scaler = GradScaler() if USE_MIXED_PRECISION else None

    # D. Start the Loop
    for epoch in range(EPOCHS):
        model.train()
        running_loss = 0.0
        batch_count = 0
        epoch_start_time = time.time()
        
        for batch_idx, (images, weathers, masks) in enumerate(dataloader):
            images = images.to(DEVICE)
            weathers = weathers.to(DEVICE)
            masks = masks.to(DEVICE)

            optimizer.zero_grad()

            if USE_MIXED_PRECISION:
                with autocast():
                    predictions = model(images, weathers)
                    loss = criterion(predictions, masks)
                scaler.scale(loss).backward()
                scaler.step(optimizer)
                scaler.update()
            else:
                predictions = model(images, weathers)
                loss = criterion(predictions, masks)
                loss.backward()
                optimizer.step()

            running_loss += loss.item()
            batch_count += 1
            
            # Print every 100 batches during epoch
            if (batch_idx + 1) % 100 == 0:
                current_loss = running_loss / batch_count
                print(f"  Epoch [{epoch+1:3d}/50] Batch [{batch_idx+1:4d}/1250] Loss: {current_loss:.4f}", flush=True)
                sys.stdout.flush()

        avg_loss = running_loss / batch_count
        epoch_time = time.time() - epoch_start_time
        eta_remaining = epoch_time * (EPOCHS - epoch - 1)
        
        print(f"[EPOCH {epoch+1:2d}/50 DONE] Loss: {avg_loss:.4f} | Time: {epoch_time:.1f}s | ETA: {eta_remaining/3600:.1f}h", flush=True)
        sys.stdout.flush()

    # E. Save the Model
    torch.save(model.state_dict(), MODEL_SAVE_PATH)
    print("\n" + "="*60)
    print("[TRAINING COMPLETE!]")
    print(f"Model saved to: {MODEL_SAVE_PATH}")
    print("="*60)

if __name__ == "__main__":
    train_model()
    
    # AUTO-START VISUALIZATION AFTER TRAINING
    print("\n" + "="*60)
    print("[AUTOMATICALLY STARTING VISUALIZATION...]")
    print("="*60 + "\n")
    
    import step6_visualize
    step6_visualize.visualize_prediction()
"""
OPTIMIZED 50-EPOCH TRAINING SCRIPT
Fast training with clear progress output
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import torchvision.transforms as transforms
import pandas as pd
import numpy as np
from PIL import Image
import os
import time
import sys

# Import model
from step4_model_architecture import GeoTemporalFusionNet

# ============================================================================
# CONFIGURATION - OPTIMIZED FOR SPEED
# ============================================================================

BATCH_SIZE = 4  # Reduced from 8 for stability
LEARNING_RATE = 0.002
EPOCHS = 50
DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

print("\n" + "="*70)
print("WILDFIRE AI - 50 EPOCH TRAINING")
print("="*70)
print(f"Device: {DEVICE}")
print(f"Batch Size: {BATCH_SIZE}")
print(f"Epochs: {EPOCHS}")
print(f"Expected Time: 2-3 hours on CPU")
print("="*70 + "\n")

CSV_PATH = os.path.join("data", "raw", "fire_locations.csv")
IMG_DIR = os.path.join("data", "raw", "images")
WEATHER_DIR = os.path.join("data", "processed", "weather")
MASK_DIR = os.path.join("data", "processed", "masks")
MODEL_SAVE_PATH = "geo_temporal_model.pth"

# ============================================================================
# DATASET
# ============================================================================

class WildfireDataset(Dataset):
    def __init__(self, csv_file):
        self.data = pd.read_csv(csv_file)
        self.img_transform = transforms.Compose([
            transforms.Resize((256, 256)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406],
                               std=[0.229, 0.224, 0.225])
        ])
        self.mask_transform = transforms.Compose([
            transforms.Resize((256, 256)),
            transforms.ToTensor()
        ])

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        row = self.data.iloc[idx]
        lat, lon = row['latitude'], row['longitude']
        
        # Load Image
        img_name = f"fire_{idx}_{lat}_{lon}.jpg"
        img_path = os.path.join(IMG_DIR, img_name)
        try:
            image = Image.open(img_path).convert("RGB")
            image = self.img_transform(image)
        except:
            image = torch.zeros((3, 256, 256))

        # Load Weather
        weather_name = f"weather_{idx}.npy"
        weather_path = os.path.join(WEATHER_DIR, weather_name)
        try:
            weather = np.load(weather_path).astype(np.float32)
        except:
            weather = np.zeros((24, 4), dtype=np.float32)
        weather = torch.tensor(weather)

        # Load Mask
        mask_name = f"fire_{idx}_{lat}_{lon}_mask.png"
        mask_path = os.path.join(MASK_DIR, mask_name)
        try:
            mask = Image.open(mask_path).convert("L")
            mask = self.mask_transform(mask)
        except:
            mask = torch.zeros((1, 256, 256))
        
        mask = (mask > 0.5).float()
        return image, weather, mask

# ============================================================================
# TRAINING FUNCTION
# ============================================================================

def train_model():
    print("[LOADING DATASET...]")
    dataset = WildfireDataset(CSV_PATH)
    dataloader = DataLoader(
        dataset, 
        batch_size=BATCH_SIZE, 
        shuffle=True,
        num_workers=0
    )
    print(f"[DATASET READY] {len(dataset)} samples, {len(dataloader)} batches\n")

    print("[INITIALIZING MODEL...]")
    model = GeoTemporalFusionNet().to(DEVICE)
    optimizer = optim.Adam(model.parameters(), lr=LEARNING_RATE)
    criterion = nn.BCEWithLogitsLoss()
    print("[MODEL READY]\n")
    
    print("[STARTING TRAINING]")
    print("-" * 70)
    
    start_time = time.time()
    
    for epoch in range(EPOCHS):
        model.train()
        running_loss = 0.0
        batch_count = 0
        epoch_start = time.time()
        
        try:
            for batch_idx, (images, weathers, masks) in enumerate(dataloader):
                images = images.to(DEVICE)
                weathers = weathers.to(DEVICE)
                masks = masks.to(DEVICE)

                optimizer.zero_grad()
                
                predictions = model(images, weathers)
                loss = criterion(predictions, masks)
                
                loss.backward()
                optimizer.step()

                running_loss += loss.item()
                batch_count += 1
        
        except Exception as e:
            print(f"ERROR in batch {batch_idx}: {str(e)}")
            print("Continuing training...")
            continue

        avg_loss = running_loss / max(batch_count, 1)
        epoch_time = time.time() - epoch_start
        total_time = time.time() - start_time
        eta_seconds = epoch_time * (EPOCHS - epoch - 1)
        
        status = "EPOCH {:2d}/50 DONE | Loss: {:.4f} | Time: {:6.1f}s | ETA: {:5.1f}min".format(
            epoch + 1, avg_loss, epoch_time, eta_seconds / 60
        )
        print(status)
        sys.stdout.flush()

    print("-" * 70)
    total_time = time.time() - start_time
    print(f"\n[TRAINING COMPLETE in {total_time/60:.1f} minutes]\n")
    
    print("[SAVING MODEL...]")
    torch.save(model.state_dict(), MODEL_SAVE_PATH)
    print(f"[MODEL SAVED to {MODEL_SAVE_PATH}]\n")

# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    try:
        train_model()
        
        print("="*70)
        print("[STARTING VISUALIZATION...]")
        print("="*70 + "\n")
        
        import step6_visualize
        step6_visualize.visualize_prediction()
        
    except Exception as e:
        print(f"\nERROR: {e}")
        print("Training failed. Check error above.")

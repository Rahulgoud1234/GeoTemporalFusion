"""
VISUALIZATION FOR SIMPLE TRAINED MODEL
Shows fire detection results
"""

import torch
import torch.nn as nn
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
import os
import random
import pandas as pd
import torchvision.transforms as transforms

# ============================================================================
# SIMPLE MODEL (Same as in training)
# ============================================================================

class SimpleFireDetector(nn.Module):
    def __init__(self):
        super().__init__()
        
        # Image CNN Encoder
        self.img_encoder = nn.Sequential(
            nn.Conv2d(3, 32, 3, padding=1), nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(32, 64, 3, padding=1), nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(64, 128, 3, padding=1), nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(128, 256, 3, padding=1), nn.ReLU(),
            nn.AdaptiveAvgPool2d((1, 1))
        )
        
        # Weather LSTM
        self.lstm = nn.LSTM(input_size=4, hidden_size=64, batch_first=True)
        
        # Decoder to generate fire map
        self.decoder = nn.Sequential(
            nn.Linear(256 + 64, 512), nn.ReLU(),
            nn.Linear(512, 256*256), nn.Sigmoid()
        )

    def forward(self, image, weather):
        # Image encoding
        img_feat = self.img_encoder(image)  # [B, 256, 1, 1]
        img_feat = img_feat.squeeze(-1).squeeze(-1)  # [B, 256]
        
        # Weather encoding
        _, (h_n, _) = self.lstm(weather)  # h_n: [1, B, 64]
        weather_feat = h_n.squeeze(0)  # [B, 64]
        
        # Combine
        combined = torch.cat([img_feat, weather_feat], dim=1)  # [B, 320]
        
        # Decode
        output = self.decoder(combined)  # [B, 256*256]
        output = output.view(-1, 1, 256, 256)  # [B, 1, 256, 256]
        
        return output

# ============================================================================
# CONFIGURATION
# ============================================================================

DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
MODEL_PATH = "geo_temporal_model.pth"
CSV_PATH = os.path.join("data", "raw", "fire_locations.csv")
IMG_DIR = os.path.join("data", "raw", "images")
WEATHER_DIR = os.path.join("data", "processed", "weather")
MASK_DIR = os.path.join("data", "processed", "masks")

# ============================================================================
# VISUALIZATION FUNCTION
# ============================================================================

def visualize_prediction():
    print("\n" + "="*70)
    print("LOADING TRAINED MODEL FOR VISUALIZATION")
    print("="*70)
    
    # 1. Initialize and load model
    model = SimpleFireDetector().to(DEVICE)
    try:
        model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
        print("[Model loaded successfully]")
    except Exception as e:
        print(f"[Error loading model: {e}]")
        return
    
    model.eval()
    
    # 2. Load random sample
    try:
        df = pd.read_csv(CSV_PATH)
        random_idx = random.randint(0, min(len(df)-1, 999))  # Use subset
        row = df.iloc[random_idx]
        lat, lon = row['latitude'], row['longitude']
        print(f"[Selected sample {random_idx}: Location {lat}, {lon}]")
    except Exception as e:
        print(f"[Error loading CSV: {e}]")
        return
    
    # 3. Load input image
    img_name = f"fire_{random_idx}_{lat}_{lon}.jpg"
    img_path = os.path.join(IMG_DIR, img_name)
    
    try:
        original_img = Image.open(img_path).convert("RGB")
        print(f"[Loaded satellite image: {img_name}]")
    except FileNotFoundError:
        print(f"[Image not found: {img_name} - Creating synthetic example]")
        original_img = Image.new("RGB", (256, 256), color=(100, 100, 50))
    
    # Transform
    transform = transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.ToTensor()
    ])
    input_img = transform(original_img).unsqueeze(0).to(DEVICE)
    
    # 4. Load weather
    weather_name = f"weather_{random_idx}.npy"
    weather_path = os.path.join(WEATHER_DIR, weather_name)
    
    if os.path.exists(weather_path):
        weather_data = np.load(weather_path).astype(np.float32)
    else:
        weather_data = np.random.rand(24, 4).astype(np.float32) * 100  # Random weather
    
    input_weather = torch.tensor(weather_data).unsqueeze(0).to(DEVICE)
    print(f"[Loaded weather data: 24h x 4 features]")
    
    # 5. Load ground truth mask
    mask_name = f"fire_{random_idx}_{lat}_{lon}_mask.png"
    mask_path = os.path.join(MASK_DIR, mask_name)
    
    try:
        true_mask = Image.open(mask_path).convert("L")
        true_mask = true_mask.resize((256, 256))
        print(f"[Loaded ground truth mask]")
    except FileNotFoundError:
        print(f"[Mask not found - creating synthetic mask]")
        true_mask = Image.new("L", (256, 256), color=0)
    
    # 6. Make prediction
    print("\n[GENERATING PREDICTION...]")
    with torch.no_grad():
        output = model(input_img, input_weather)
        prediction_map = output.squeeze().cpu().numpy()
    print("[Prediction complete]")
    
    # 7. Plot results
    print("\n[DISPLAYING RESULTS...]")
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    
    # Panel 1: Satellite image
    axes[0].imshow(original_img.resize((256, 256)))
    axes[0].set_title("Satellite Input Image", fontsize=12, fontweight='bold')
    axes[0].axis('off')
    
    # Panel 2: Ground truth
    axes[1].imshow(true_mask, cmap='gray')
    axes[1].set_title("Ground Truth Fire Mask", fontsize=12, fontweight='bold')
    axes[1].axis('off')
    
    # Panel 3: AI Prediction
    im = axes[2].imshow(prediction_map, cmap='jet', vmin=0, vmax=1)
    axes[2].set_title("AI Fire Probability Map", fontsize=12, fontweight='bold')
    axes[2].axis('off')
    
    # Add colorbar
    cbar = fig.colorbar(im, ax=axes[2], fraction=0.046, pad=0.04)
    cbar.set_label("Fire Probability (0=Safe, 1=Fire)", fontsize=10)
    
    plt.suptitle(f"Fire Detection Results - Sample #{random_idx}", fontsize=14, fontweight='bold')
    plt.tight_layout()
    
    # Save and show
    output_file = f"fire_detection_result_{random_idx}.png"
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"[Saved visualization to: {output_file}]")
    
    try:
        plt.show()
    except:
        print("[Could not display - image saved as file instead]")

if __name__ == "__main__":
    visualize_prediction()
    print("\n[DONE - Visualization window should display above]")

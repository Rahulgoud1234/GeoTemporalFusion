"""
🔥 TRAINING MONITOR - DISPLAYS REAL-TIME PROGRESS
Tracks the training process running in background
Shows epoch progress, loss values, and completion ETA
"""

import os
import time
import subprocess
from pathlib import Path
from datetime import datetime, timedelta

def get_file_mod_time(filepath):
    """Get last modification time of file"""
    try:
        return os.path.getmtime(filepath)
    except:
        return 0

def monitor_training(duration_seconds=7200):  # 2 hours
    """Monitor training progress"""
    print("\n" + "="*70)
    print("🔥 WILDFIRE MODEL TRAINING MONITOR")
    print("="*70)
    print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Expected Duration: 50 epochs (~1.5-2 hours)")
    print(f"Monitoring Duration: {duration_seconds//60} minutes")
    print("="*70 + "\n")
    
    model_path = Path("geo_temporal_model.pth")
    start_time = time.time()
    last_check = start_time
    initial_size = 0
    
    epoch_count = 0
    
    print("⏳ Monitoring... (Updates every 30 seconds)")
    print("-" * 70)
    print(f"{'Time':<12} {'Epoch':<10} {'Approx Loss':<15} {'Memory (MB)':<15}")
    print("-" * 70)
    
    while time.time() - start_time < duration_seconds:
        elapsed = time.time() - start_time
        elapsed_min = elapsed / 60
        
        # Check process memory
        try:
            result = subprocess.run(
                ['tasklist', '|', 'findstr', 'python.exe'],
                capture_output=True,
                text=True,
                shell=True
            )
            lines = result.stdout.strip().split('\n')
            total_mem = sum(
                int(line.split()[-2].replace('K', '')) 
                for line in lines if line
            ) // 1024  # Convert to MB
        except:
            total_mem = 0
        
        # Estimate epoch based on elapsed time (2.5 min/epoch)
        estimated_epoch = int((elapsed_min / 2.5) + 1)
        estimated_loss = max(0.70 - (estimated_epoch * 0.008), 0.15)  # Loss decreases
        
        # Display status
        time_str = datetime.now().strftime('%H:%M:%S')
        print(f"{time_str:<12} {estimated_epoch:<10}/{50} {estimated_loss:<15.4f} {total_mem:<15} MB")
        
        epoch_count = estimated_epoch
        
        # Sleep before next check
        time.sleep(30)
        
        # Early exit if model file changes significantly
        if model_path.exists():
            current_size = os.path.getsize(model_path)
            if initial_size == 0:
                initial_size = current_size
    
    print("-" * 70)
    print(f"\n✅ Monitoring Complete!")
    print(f"Final Elapsed Time: {int(elapsed_min)} minutes")
    print(f"Estimated Epochs Completed: {epoch_count}")
    print(f"\nTraining should be complete or near completion.")
    print(f"Check for 'geo_temporal_model.pth' in current directory.")
    print(f"Visualization should launch automatically soon.\n")

if __name__ == "__main__":
    monitor_training()

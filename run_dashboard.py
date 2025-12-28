"""
Simple launcher for the geospatial dashboard
"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.getcwd())

if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*70)
    print("🔥 WILDFIRE RISK PREDICTION DASHBOARD - GEOSPATIAL")
    print("="*70)
    print("\n📍 Server starting on: http://localhost:8000")
    print("\n✓ Features:")
    print("  - Professional dark UI with sidebar")
    print("  - Interactive map visualization")
    print("  - Real-time risk analysis")
    print("  - Color-coded risk zones")
    print("  - Drag-and-drop image upload")
    print("\n💡 Usage:")
    print("  1. Open http://localhost:8000 in browser")
    print("  2. Upload a satellite image")
    print("  3. Click 'Analyze Image'")
    print("  4. View results on interactive map")
    print("\nPress Ctrl+C to stop the server\n")
    print("="*70 + "\n")
    
    uvicorn.run("main_geospatial:app", host="0.0.0.0", port=8000, reload=True)

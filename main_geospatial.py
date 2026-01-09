import uvicorn
from fastapi import FastAPI, Body, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import random
import math
from datetime import datetime, timedelta
import json

# ==========================================
# 1. BACKEND CONFIGURATION
# ==========================================

app = FastAPI(title="Eco-Sentinel v6.0 - Futurist Edition", version="6.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalysisRequest(BaseModel):
    center: dict
    area_hectares: float


# Real-world recent wildfire locations (simulated database)
RECENT_WILDFIRES = [
    # North America
    {
        "name": "California Wildfire Zone",
        "lat": 35.1395,
        "lng": -119.1957,
        "risk": 0.95,
        "date": "2025-12-27",
    },
    {
        "name": "Oregon Fire Corridor",
        "lat": 43.8041,
        "lng": -120.5542,
        "risk": 0.87,
        "date": "2025-12-27",
    },
    {
        "name": "British Columbia Fires",
        "lat": 54.7254,
        "lng": -127.6476,
        "risk": 0.82,
        "date": "2025-12-26",
    },
    {
        "name": "Mexico Northern Fires",
        "lat": 29.7437,
        "lng": -106.4278,
        "risk": 0.78,
        "date": "2025-12-25",
    },
    # South America
    {
        "name": "Amazon Rainforest Hotspot",
        "lat": -3.4653,
        "lng": -62.2159,
        "risk": 0.88,
        "date": "2025-12-26",
    },
    {
        "name": "Brazil Cerrado Fires",
        "lat": -10.2044,
        "lng": -55.7146,
        "risk": 0.84,
        "date": "2025-12-27",
    },
    {
        "name": "Bolivia Fire Zone",
        "lat": -15.4730,
        "lng": -64.0543,
        "risk": 0.81,
        "date": "2025-12-25",
    },
    {
        "name": "Chilean Patagonia",
        "lat": -51.5097,
        "lng": -72.3045,
        "risk": 0.76,
        "date": "2025-12-24",
    },
    # Europe
    {
        "name": "Mediterranean Crisis Zone",
        "lat": 43.5890,
        "lng": 7.1625,
        "risk": 0.79,
        "date": "2025-12-24",
    },
    {
        "name": "Greece Wildfire Region",
        "lat": 39.0742,
        "lng": 21.8243,
        "risk": 0.80,
        "date": "2025-12-27",
    },
    {
        "name": "Spain Southern Fires",
        "lat": 36.7372,
        "lng": -3.7491,
        "risk": 0.77,
        "date": "2025-12-26",
    },
    {
        "name": "Portugal Wildfire Zone",
        "lat": 40.2637,
        "lng": -8.2241,
        "risk": 0.74,
        "date": "2025-12-25",
    },
    {
        "name": "Italy Mediterranean Fires",
        "lat": 41.8719,
        "lng": 12.5674,
        "risk": 0.75,
        "date": "2025-12-27",
    },
    # Africa
    {
        "name": "Sahara Fire Belt",
        "lat": 21.9069,
        "lng": 5.5471,
        "risk": 0.85,
        "date": "2025-12-27",
    },
    {
        "name": "East Africa Fires",
        "lat": -1.2864,
        "lng": 36.8172,
        "risk": 0.83,
        "date": "2025-12-26",
    },
    {
        "name": "Madagascar Wildfires",
        "lat": -18.7669,
        "lng": 46.8691,
        "risk": 0.79,
        "date": "2025-12-25",
    },
    {
        "name": "Southern Africa Zone",
        "lat": -24.6282,
        "lng": 25.9245,
        "risk": 0.81,
        "date": "2025-12-27",
    },
    # Asia
    {
        "name": "Siberia Fire Zone",
        "lat": 61.5240,
        "lng": 104.2554,
        "risk": 0.75,
        "date": "2025-12-23",
    },
    {
        "name": "Indonesian Peatlands",
        "lat": -2.5489,
        "lng": 113.0213,
        "risk": 0.81,
        "date": "2025-12-27",
    },
    {
        "name": "Southeast Asia Fires",
        "lat": 13.7563,
        "lng": 100.5018,
        "risk": 0.77,
        "date": "2025-12-26",
    },
    {
        "name": "India Forest Fires",
        "lat": 21.7679,
        "lng": 78.8711,
        "risk": 0.76,
        "date": "2025-12-25",
    },
    {
        "name": "China Mountain Fires",
        "lat": 35.8617,
        "lng": 104.1954,
        "risk": 0.73,
        "date": "2025-12-24",
    },
    # Pacific/Oceania
    {
        "name": "Australia Bushfire Region",
        "lat": -25.2744,
        "lng": 133.7751,
        "risk": 0.82,
        "date": "2025-12-25",
    },
    {
        "name": "New Zealand Alpine Fires",
        "lat": -43.5890,
        "lng": 172.8762,
        "risk": 0.71,
        "date": "2025-12-26",
    },
    # Middle East
    {
        "name": "Middle East Crisis Zone",
        "lat": 34.5553,
        "lng": 46.2754,
        "risk": 0.79,
        "date": "2025-12-27",
    },
]


@app.get("/api/live-wildfires")
async def get_live_wildfires():
    """Return real-world recent wildfire locations"""
    return {
        "wildfires": RECENT_WILDFIRES,
        "total": len(RECENT_WILDFIRES),
        "last_updated": datetime.now().isoformat(),
    }


@app.post("/api/analyze")
async def analyze(request: AnalysisRequest):
    # Add error handling for missing data
    try:
        center_lat = request.center.get("lat", 0)
        center_lng = request.center.get("lng", 0)

        if not center_lat or not center_lng:
            return JSONResponse(
                status_code=400,
                content={"error": "Missing latitude or longitude in center"},
            )

        # Simulate advanced AI processing with REALISTIC values
        random.seed(int(center_lat * 1000 + center_lng))

        # More realistic risk score (0.1 to 0.9)
        risk = random.uniform(0.15, 0.85)

        hotspots = []

        # Realistic weather data
        temp_celsius = random.randint(18, 48)
        humidity = random.randint(15, 95)
        wind_kmh = random.randint(5, 120)

        # Generate 3-8 hotspots
        if risk > 0.2:
            for _ in range(random.randint(3, 8)):
                lat_offset = random.uniform(-0.03, 0.03)
                lng_offset = random.uniform(-0.03, 0.03)

                # Realistic temperatures for fire (Kelvin)
                temp_k = random.randint(300, 1200)  # 27°C to 927°C

                hotspots.append(
                    {
                        "lat": request.center["lat"] + lat_offset,
                        "lng": request.center["lng"] + lng_offset,
                        "temp_kelvin": temp_k,
                        "temp_celsius": temp_k - 273,
                        "confidence": random.uniform(0.65, 0.99),
                        "sensor": random.choice(
                            ["MODIS (Aqua)", "VIIRS (Noaa-20)", "Sentinel-2"]
                        ),
                        "vegetation": random.choice(
                            [
                                "Tropical Forest",
                                "Temperate Forest",
                                "Grassland",
                                "Urban-Wildland",
                                "Savanna",
                            ]
                        ),
                        "fire_intensity": random.choice(
                            ["Low", "Medium", "High", "Critical"]
                        ),
                        "chem": {
                            "co2": random.randint(380, 850),  # PPM
                            "pm25": random.randint(15, 500),  # µg/m³
                            "co": random.randint(100, 2000),  # PPB
                            "no2": random.randint(5, 200),  # PPB
                        },
                        "spread_rate": round(random.uniform(0.5, 15.0), 1),  # km/h
                    }
                )

        # Calculate prediction size (area spread in next 24h)
        prediction_area = round(random.uniform(50, 5000), 1)  # hectares

        # Generate 72-hour burn perimeter predictions
        burn_perimeters = []
        base_lat = request.center["lat"]
        base_lng = request.center["lng"]

        for hour in [24, 48, 72]:
            # Expand perimeter based on wind and fire spread
            expansion_factor = (hour / 24) * 0.02
            perimeter = []
            for angle in range(0, 360, 30):
                rad = math.radians(angle)
                # Add variation based on wind direction (simulated)
                lat = base_lat + (expansion_factor * math.sin(rad))
                lng = base_lng + (expansion_factor * math.cos(rad))
                perimeter.append([lat, lng])
            perimeter.append(perimeter[0])  # Close the polygon
            burn_perimeters.append(
                {
                    "hours": hour,
                    "perimeter": perimeter,
                    "probability": max(0.3, risk - (hour / 72) * 0.2),
                }
            )

        return {
            "risk_score": risk,
            "hotspots": hotspots,
            "weather": {
                "temp_celsius": temp_celsius,
                "temp_fahrenheit": round(temp_celsius * 9 / 5 + 32),
                "wind_kmh": wind_kmh,
                "wind_mph": round(wind_kmh * 0.621371),
                "humidity": humidity,
                "air_quality_index": random.randint(50, 500),
                "uv_index": random.randint(0, 12),
            },
            "prediction_id": f"QNTM-{random.randint(1000, 9999)}",
            "prediction_size_hectares": prediction_area,
            "fire_spread_velocity_kmh": round(random.uniform(1, 20), 1),
            "server_status": "ONLINE",
            "timestamp": datetime.now().isoformat(),
            "forecast_hours": 24,
            "burn_perimeters": burn_perimeters,
        }
    except Exception as e:
        return JSONResponse(
            status_code=500, content={"error": f"Analysis failed: {str(e)}"}
        )


@app.get("/api/geocode")
async def geocode(city: str):
    """Geocoding for city search with comprehensive world city database"""
    # Comprehensive global cities database with accurate coordinates
    coords = {
        # India
        "bangalore": [12.9716, 77.5946],
        "mumbai": [19.0760, 72.8777],
        "delhi": [28.6139, 77.2090],
        "new delhi": [28.6139, 77.2090],
        "hyderabad": [17.3850, 78.4867],
        "pune": [18.5204, 73.8567],
        "kolkata": [22.5726, 88.3639],
        "chennai": [13.0827, 80.2707],
        "jaipur": [26.9124, 75.7873],
        "lucknow": [26.8467, 80.9462],
        "chandigarh": [30.7333, 76.7794],
        "ahmedabad": [23.0225, 72.5714],
        "surat": [21.1458, 72.8336],
        "bhopal": [23.1815, 79.9864],
        "indore": [22.7196, 75.8577],
        "nagpur": [21.1458, 79.0882],
        "visakhapatnam": [17.6869, 83.2185],
        "kochi": [9.9312, 76.2673],
        "goa": [15.2993, 73.8243],
        "udaipur": [24.5854, 73.7125],
        "varanasi": [25.3176, 82.9739],
        "jodhpur": [26.2389, 73.0243],
        # USA
        "california": [36.7783, -119.4179],
        "los angeles": [34.0522, -118.2437],
        "san francisco": [37.7749, -122.4194],
        "san diego": [32.7157, -117.1611],
        "new york": [40.7128, -74.0060],
        "chicago": [41.8781, -87.6298],
        "houston": [29.7604, -95.3698],
        "phoenix": [33.4484, -112.0742],
        "philadelphia": [39.9526, -75.1652],
        "san antonio": [29.4241, -98.4936],
        "denver": [39.7392, -104.9903],
        "seattle": [47.6062, -122.3321],
        "boston": [42.3601, -71.0589],
        "miami": [25.7617, -80.1918],
        "atlanta": [33.7490, -84.3880],
        "las vegas": [36.1699, -115.1398],
        "portland": [45.5152, -122.6784],
        # Europe
        "london": [51.5074, -0.1278],
        "paris": [48.8566, 2.3522],
        "berlin": [52.5200, 13.4050],
        "madrid": [40.4168, -3.7038],
        "barcelona": [41.3851, 2.1734],
        "amsterdam": [52.3676, 4.9041],
        "rome": [41.9028, 12.4964],
        "milan": [45.4642, 9.1900],
        "venice": [45.4408, 12.3155],
        "athens": [37.9838, 23.7275],
        "istanbul": [41.0082, 28.9784],
        "prague": [50.0755, 14.4378],
        "budapest": [47.4979, 19.0402],
        "warsaw": [52.2297, 21.0122],
        "vienna": [48.2082, 16.3738],
        "zurich": [47.3769, 8.5472],
        "geneva": [46.2022, 6.1433],
        "lisbon": [38.7223, -9.1393],
        "dublin": [53.3498, -6.2603],
        "moscow": [55.7558, 37.6173],
        "st petersburg": [59.9311, 30.3609],
        # Asia-Pacific
        "sydney": [-33.8688, 151.2093],
        "melbourne": [-37.8136, 144.9631],
        "brisbane": [-27.4698, 153.0251],
        "auckland": [-37.0882, 174.8860],
        "tokyo": [35.6762, 139.6503],
        "osaka": [34.6937, 135.5023],
        "bangkok": [13.7563, 100.5018],
        "ho chi minh": [10.7769, 106.7009],
        "hanoi": [21.0285, 105.8542],
        "singapore": [1.3521, 103.8198],
        "hong kong": [22.3193, 114.1694],
        "shanghai": [31.2304, 121.4737],
        "beijing": [39.9042, 116.4074],
        "kuala lumpur": [3.1390, 101.6869],
        "jakarta": [-6.2088, 106.8456],
        "manila": [14.5994, 120.9842],
        "seoul": [37.5665, 126.9780],
        # Middle East & Africa
        "dubai": [25.2048, 55.2708],
        "cairo": [30.0444, 31.2357],
        "johannesburg": [-26.2023, 28.0436],
        "lagos": [6.5244, 3.3792],
        "nairobi": [-1.2864, 36.8172],
        "capetown": [-33.9249, 18.4241],
        "tel aviv": [32.0853, 34.7818],
        "beirut": [33.8886, 35.4955],
        "riyadh": [24.7136, 46.6753],
        # South America
        "amazon": [-3.4653, -62.2159],
        "sao paulo": [-23.5505, -46.6333],
        "rio de janeiro": [-22.9068, -43.1729],
        "buenos aires": [-34.6037, -58.3816],
        "bogota": [4.7110, -74.0721],
        "lima": [-12.0464, -77.0428],
        "santiago": [-33.8688, -151.2093],
        # Wildfire hotspots
        "california fires": [35.1395, -119.1957],
        "siberia": [61.5240, 104.2554],
        "australia": [-25.2744, 133.7751],
        "mediterranean": [43.5890, 7.1625],
        "amazon rainforest": [-3.4653, -62.2159],
    }

    city_lower = city.lower().strip()
    if city_lower in coords:
        return {
            "lat": coords[city_lower][0],
            "lng": coords[city_lower][1],
            "name": city,
        }

    # If city not found in database, return error instead of defaulting to India
    return {"error": f"City '{city}' not found", "lat": None, "lng": None, "name": city}


@app.get("/", response_class=HTMLResponse)
async def serve_ui():
    return html_code


# ==========================================
# 2. THE FUTURISTIC FRONTEND (HTML/CSS/JS)
# ==========================================

html_code = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Eco-Sentinel | FUTURE COMMAND</title>
    <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='75' font-size='75' fill='%23ff003c'>🔥</text></svg>">
    
    <script src="https://cdn.tailwindcss.com?plugins=forms@0.5.0"></script>
    <script>
        tailwindcss.config = { 
            corePlugins: { preflight: true }
        };
    </script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet.draw/1.0.4/leaflet.draw.js"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet.draw/1.0.4/leaflet.draw.css"/>

    <link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@500;700&display=swap" rel="stylesheet">

    <style>
        /* --- FUTURISTIC THEME VARIABLES --- */
        :root {
            --neon-blue: #00f3ff;
            --neon-red: #ff003c;
            --neon-green: #0aff0a;
            --glass-bg: rgba(10, 15, 30, 0.85);
            --hud-border: 1px solid rgba(0, 243, 255, 0.3);
        }

        * {
            transition: background-color 0.3s ease, color 0.3s ease;
        }

        body {
            font-family: 'Rajdhani', sans-serif;
            background-color: #000;
            color: #fff;
            overflow: hidden;
        }

        body.light-mode {
            background-color: #f5f5f5;
            color: #333;
        }

        body.light-mode .hud-card {
            background: rgba(255, 255, 255, 0.95);
            border: 1px solid rgba(0, 100, 200, 0.3);
            color: #333;
        }

        body.light-mode #terminal {
            background: #fff;
            color: #333;
            border-color: #ccc;
        }

        /* --- 3D MAP TRANSFORM --- */
        #map-wrapper {
            transition: transform 1s cubic-bezier(0.175, 0.885, 0.32, 1.275);
            transform-style: preserve-3d;
        }
        .holo-mode #map-wrapper {
            transform: perspective(2000px) rotateX(45deg) scale(0.9);
            box-shadow: 0 50px 100px rgba(0, 243, 255, 0.2);
            border: 2px solid var(--neon-blue);
        }

        /* --- GLITCH EFFECT --- */
        .glitch-overlay {
            position: absolute; top:0; left:0; width:100%; height:100%;
            background: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100"><filter id="noise"><feTurbulence baseFrequency="0.9" numOctaves="4" /></filter><rect width="100" height="100" fill="%23000" filter="url(%23noise)"/></svg>');
            opacity: 0.03; pointer-events: none; z-index: 999;
            mix-blend-mode: overlay;
            display: none;
        }
        .raw-feed .glitch-overlay { display: block; }

        /* --- HUD ELEMENTS --- */
        .hud-card {
            background: var(--glass-bg);
            border: var(--hud-border);
            backdrop-filter: blur(10px);
            box-shadow: 0 0 20px rgba(0, 243, 255, 0.1);
            clip-path: polygon(10px 0, 100% 0, 100% calc(100% - 10px), calc(100% - 10px) 100%, 0 100%, 0 10px);
        }

        .scan-line {
            width: 100%; height: 2px; background: var(--neon-green);
            position: absolute; top: 0; animation: scan 3s linear infinite;
            box-shadow: 0 0 15px var(--neon-green); opacity: 0;
        }
        .scanning .scan-line { opacity: 1; }

        @keyframes scan { 0% {top:0%} 100% {top:100%} }

        /* --- HIDE LEAFLET DRAW UNWANTED TOOLS --- */
        .leaflet-draw-toolbar a[title="Draw a circle"], 
        .leaflet-draw-toolbar a[title="Draw a circlemarker"],
        .leaflet-draw-toolbar a[title="Draw a rectangle"],
        .leaflet-draw-toolbar a[title="Draw a polyline"],
        .leaflet-draw-toolbar a.leaflet-draw-draw-circle,
        .leaflet-draw-toolbar a.leaflet-draw-draw-circlemarker,
        .leaflet-draw-toolbar a.leaflet-draw-draw-rectangle,
        .leaflet-draw-toolbar a.leaflet-draw-draw-polyline {
            display: none !important;
        }

        /* --- DRONE ANIMATION --- */
        .drone-icon {
            font-size: 20px; color: var(--neon-blue);
            filter: drop-shadow(0 0 5px var(--neon-blue));
            animation: droneFloat 3s ease-in-out infinite;
        }

        @keyframes droneFloat { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-10px); } }

        /* --- QUANTUM CORE SPINNER --- */
        .quantum-ring {
            border: 2px solid transparent; border-top: 2px solid var(--neon-blue);
            border-radius: 50%; animation: spin 2s linear infinite;
        }
        @keyframes spin { 0% {transform: rotate(0deg)} 100% {transform: rotate(360deg)} }

        /* --- NEURAL NETWORK --- */
        canvas#neural-canvas {
            width: 100%; height: 100%;
        }

        /* --- TICKER TAPE --- */
        .ticker-wrap {
            position: fixed; bottom: 0; width: 100%; background: #000;
            border-top: 1px solid var(--neon-blue); height: 30px; z-index: 2000;
            overflow: hidden; white-space: nowrap;
        }
        .ticker { display: inline-block; animation: marquee 20s linear infinite; }
        @keyframes marquee { 0% { transform: translateX(100%); } 100% { transform: translateX(-100%); } }

        /* --- TIMELINE SLIDER --- */
        input[type=range] {
            -webkit-appearance: none; width: 100%; background: transparent;
        }
        input[type=range]::-webkit-slider-thumb {
            -webkit-appearance: none; height: 16px; width: 16px; border-radius: 50%;
            background: var(--neon-blue); margin-top: -6px; box-shadow: 0 0 10px var(--neon-blue);
        }
        input[type=range]::-webkit-slider-runnable-track {
            width: 100%; height: 4px; background: #333;
        }

        /* --- TOAST NOTIFICATIONS --- */
        .toast {
            position: fixed; bottom: 50px; left: 50%; transform: translateX(-50%);
            background: rgba(0, 243, 255, 0.9); color: #000; padding: 12px 20px;
            border-radius: 4px; box-shadow: 0 0 20px rgba(0, 243, 255, 0.5);
            z-index: 3000; animation: slideUp 0.3s ease-out;
        }
        @keyframes slideUp { from { transform: translateX(-50%) translateY(100px); } to { transform: translateX(-50%) translateY(0); } }

        /* --- GAUGE --- */
        .gauge-container {
            width: 100%; height: 80px; position: relative;
        }
        .gauge-svg {
            width: 100%; height: 100%;
        }

        /* --- WIND VECTORS --- */
        .wind-arrow {
            position: absolute;
            color: var(--neon-green);
            opacity: 0.7;
            filter: drop-shadow(0 0 5px var(--neon-green));
        }

        /* --- SIDEBAR COLLAPSE --- */
        .sidebar {
            transition: width 0.3s ease;
        }
        .sidebar.collapsed {
            width: 60px;
        }
        .sidebar.collapsed .sidebar-text {
            display: none;
        }

        /* --- ANIMATED GAUGE --- */
        #risk-gauge {
            width: 100%; height: 60px;
        }

        /* --- SERVER STATUS --- */
        .status-indicator {
            width: 8px; height: 8px; background: var(--neon-green);
            border-radius: 50%; animation: pulse 1s infinite;
            display: inline-block; margin-right: 5px;
        }
        @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }

    </style>
</head>
<body>

    <div id="glitch-layer" class="glitch-overlay"></div>

    <div class="flex h-screen w-full relative">
        
        <div id="sidebar" class="sidebar w-[420px] h-full hud-card flex flex-col relative z-50 p-6">
            
            <div class="flex items-center gap-4 mb-8 border-b border-gray-700 pb-4 justify-between">
                <div class="flex items-center gap-4">
                    <div class="w-12 h-12 relative flex items-center justify-center">
                        <div class="quantum-ring absolute inset-0"></div> <i class="fas fa-biohazard text-xl text-cyan-400"></i>
                    </div>
                    <div>
                        <h1 class="font-[Orbitron] text-2xl tracking-widest text-white sidebar-text">ECO-SENTINEL</h1>
                        <div class="text-[10px] text-cyan-500 tracking-[0.3em] sidebar-text">QUANTUM DEFENSE SYS</div>
                    </div>
                </div>
                <button onclick="toggleSidebar()" class="text-cyan-400 hover:text-cyan-300 text-lg">
                    <i class="fas fa-bars"></i>
                </button>
            </div>

            <div class="flex justify-between items-center mb-4">
                <span class="text-xs text-gray-500 sidebar-text">DISPLAY MODE</span>
                <button onclick="toggleTheme()" class="text-2xl transition-all" id="theme-btn" title="Toggle Dark/Light Mode">
                    <i class="fas fa-moon text-yellow-400"></i>
                </button>
            </div>

            <div class="space-y-4 flex-1 overflow-y-auto">
                
                <div class="bg-gray-900/50 p-4 rounded border border-gray-700">
                    <div class="flex justify-between mb-2">
                        <span class="text-xs text-gray-400 sidebar-text">TARGET AREA</span>
                        <span id="area-display" class="text-cyan-400 font-mono">0.00 HA</span>
                    </div>
                    <button id="scan-btn" onclick="initiateScan()" class="w-full bg-cyan-900/80 hover:bg-cyan-600 border border-cyan-500 text-cyan-100 py-3 rounded tracking-widest font-bold transition-all shadow-[0_0_15px_rgba(0,243,255,0.3)] sidebar-text">
                        INITIATE SCAN
                    </button>
                </div>

                <div class="sidebar-text">
                    <label class="text-xs text-gray-400 mb-2 block">CITY SEARCH</label>
                    <div class="flex gap-2">
                        <input type="text" id="city-search" placeholder="Bangalore..." class="flex-1 bg-black/50 border border-cyan-500 text-white px-2 py-2 text-xs rounded">
                        <button onclick="searchCity()" class="bg-cyan-900/80 border border-cyan-500 text-cyan-100 px-4 py-2 rounded">GO</button>
                    </div>
                </div>

                <button onclick="showCriticalHotspots()" class="w-full bg-orange-900/80 hover:bg-orange-600 border border-orange-500 text-orange-100 py-3 rounded tracking-widest font-bold transition-all shadow-[0_0_15px_rgba(255,140,0,0.3)] sidebar-text">
                    <i class="fas fa-exclamation-triangle mr-2"></i> CRITICAL HOTSPOTS GLOBAL
                </button>

                <div class="grid grid-cols-2 gap-2">
                    <button onclick="toggleHolo()" class="hud-card p-3 hover:bg-white/5 text-xs text-cyan-300">
                        <i class="fas fa-cube mb-1 block text-lg"></i> <span class="sidebar-text">3D HOLO</span>
                    </button>
                    <button onclick="toggleRawFeed()" class="hud-card p-3 hover:bg-white/5 text-xs text-red-300">
                        <i class="fas fa-satellite-dish mb-1 block text-lg"></i> <span class="sidebar-text">RAW FEED</span>
                    </button>
                </div>

                <div class="grid grid-cols-2 gap-2">
                    <button onclick="toggleMapType()" class="hud-card p-3 hover:bg-white/5 text-xs text-green-300">
                        <i class="fas fa-map mb-1 block text-lg"></i> <span class="sidebar-text">MAP TYPE</span>
                    </button>
                    <button onclick="exportPDF()" class="hud-card p-3 hover:bg-white/5 text-xs text-purple-300">
                        <i class="fas fa-file-pdf mb-1 block text-lg"></i> <span class="sidebar-text">EXPORT PDF</span>
                    </button>
                </div>

                <button onclick="deployDrones()" id="drone-btn" disabled class="w-full hud-card p-3 text-left text-xs text-yellow-300 hover:bg-yellow-900/20 disabled:opacity-30 sidebar-text">
                    <i class="fas fa-fighter-jet mr-2"></i> DEPLOY AUTONOMOUS SWARM
                </button>

                <button onclick="activateRain()" id="rain-btn" disabled class="w-full hud-card p-3 text-left text-xs text-blue-300 hover:bg-blue-900/20 disabled:opacity-30 sidebar-text">
                    <i class="fas fa-cloud-showers-heavy mr-2"></i> CLOUD SEEDING (MITIGATION)
                </button>

                <div class="p-4 border border-gray-800 rounded bg-black/40">
                    <div class="flex justify-between text-[10px] text-gray-500 mb-2">
                        <span class="sidebar-text">NOW</span>
                        <span class="text-red-500 animate-pulse sidebar-text">PREDICTIVE MODEL (+24H)</span>
                    </div>
                    <input type="range" min="0" max="24" value="0" id="time-slider" oninput="updateTimeProjection(this.value)">
                </div>

                <div id="weather-hud" class="hidden p-3 border border-blue-500/30 bg-blue-900/10 rounded">
                    <div class="text-[10px] text-blue-400 mb-2 border-b border-blue-900 sidebar-text">WEATHER CONDITIONS</div>
                    <div class="grid grid-cols-2 gap-2 text-[9px] text-white">
                        <div><span class="text-blue-300">TEMP:</span> <span id="weather-temp">--°C</span></div>
                        <div><span class="text-blue-300">HUMIDITY:</span> <span id="weather-humidity">--%</span></div>
                        <div><span class="text-blue-300">WIND:</span> <span id="weather-wind">-- km/h</span></div>
                        <div><span class="text-blue-300">UV INDEX:</span> <span id="weather-uv">--</span></div>
                        <div><span class="text-blue-300">AIR QUALITY:</span> <span id="weather-aqi">--</span></div>
                    </div>
                </div>

                <div id="chem-hud" class="hidden p-3 border border-red-500/30 bg-red-900/10 rounded">
                    <div class="text-[10px] text-red-400 mb-2 border-b border-red-900 sidebar-text">ATMOSPHERIC ANALYSIS</div>
                    <div class="grid grid-cols-2 gap-2 text-[9px] text-white">
                        <div>
                            <div class="text-sm font-mono text-red-300" id="co2-val">--</div>
                            <div class="text-[8px] text-gray-400 sidebar-text">CO2 PPM</div>
                        </div>
                        <div>
                            <div class="text-sm font-mono text-orange-300" id="pm-val">--</div>
                            <div class="text-[8px] text-gray-400 sidebar-text">PM 2.5 µg/m³</div>
                        </div>
                        <div>
                            <div class="text-sm font-mono text-yellow-300" id="co-val">--</div>
                            <div class="text-[8px] text-gray-400 sidebar-text">CO PPB</div>
                        </div>
                        <div>
                            <div class="text-sm font-mono text-green-300" id="no2-val">--</div>
                            <div class="text-[8px] text-gray-400 sidebar-text">NO2 PPB</div>
                        </div>
                    </div>
                </div>

                <div id="prediction-hud" class="hidden p-3 border border-purple-500/30 bg-purple-900/10 rounded">
                    <div class="text-[10px] text-purple-400 mb-2 border-b border-purple-900 sidebar-text">FIRE SPREAD PREDICTION</div>
                    <div class="grid grid-cols-2 gap-2 text-[9px] text-white">
                        <div>
                            <div class="text-sm font-mono text-purple-300" id="pred-size">--</div>
                            <div class="text-[8px] text-gray-400 sidebar-text">24h Spread (HA)</div>
                        </div>
                        <div>
                            <div class="text-sm font-mono text-orange-300" id="pred-velocity">--</div>
                            <div class="text-[8px] text-gray-400 sidebar-text">Spread Rate (km/h)</div>
                        </div>
                    </div>
                </div>

                <div id="sensor-info" class="hidden p-3 border border-green-500/30 bg-green-900/10 rounded text-xs">
                    <div class="text-green-400 mb-2 border-b border-green-900 sidebar-text">SENSOR INTELLIGENCE</div>
                    <div id="sensor-details" class="space-y-1 text-[9px]"></div>
                </div>

                <div class="p-3 border border-blue-500/30 bg-blue-900/10 rounded">
                    <div class="text-[10px] text-blue-400 mb-2 sidebar-text">SYSTEM STATUS</div>
                    <div class="text-[10px] text-white">
                        <span class="status-indicator"></span> <span class="sidebar-text">SERVER: ONLINE</span>
                    </div>
                </div>

            </div>

            <div id="terminal" class="h-32 bg-black border-t border-cyan-900 font-mono text-[10px] text-green-500 p-2 overflow-y-auto">
                <div>> SYSTEM READY...</div>
                <div>> WAITING FOR VECTOR INPUT...</div>
            </div>
        </div>

        <div class="flex-1 relative bg-gray-900 overflow-hidden perspective-container">
            <canvas id="neural-canvas" class="absolute inset-0 pointer-events-none opacity-20 z-0"></canvas>

            <div id="map-wrapper" class="w-full h-full relative z-10">
                <div id="scanner" class="scan-line z-50"></div>
                <div id="map" class="w-full h-full"></div>
            </div>

            <div class="absolute top-5 right-5 z-50 flex gap-4">
                <div class="bg-black/80 border border-green-500 px-4 py-2 rounded text-green-400 font-mono text-sm">
                    <i class="fas fa-wifi animate-pulse"></i> SENTINEL-2 LINKED
                </div>
            </div>

            <div id="coordinates" class="absolute bottom-10 right-5 z-50 bg-black/80 border border-cyan-500 px-4 py-2 rounded text-cyan-400 font-mono text-xs">
                LAT: 0.0000 LNG: 0.0000
            </div>
        </div>
    </div>

    <div class="ticker-wrap">
        <div class="ticker font-mono text-cyan-500 text-sm py-1">
             +++ GLOBAL ALERT NETWORK +++ NASA FIRMS: ONLINE +++ ESA COPERNICUS: SYNCED +++ ISRO BHUVAN: ACTIVE +++ CALFIRE: STANDBY +++ AMAZON WATCH: MONITORING +++ 
        </div>
    </div>

    <script>
        // --- CONFIG ---
        let mapType = 'satellite'; // satellite or street
        let currentTheme = 'dark'; // dark or light
        
        const map = L.map('map', {zoomControl: false, worldCopyJump: false}).setView([20, 78], 5);
        
        // Initial satellite layer
        let satelliteLayer = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
            attribution: 'Tiles © Esri'
        }).addTo(map);
        
        let streetLayer = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors'
        });
        
        // Draw Tools
        const drawnItems = new L.FeatureGroup().addTo(map);
        new L.Control.Draw({
            draw: { polygon: true, rectangle: false, circle: false, marker: false, polyline: false },
            edit: { featureGroup: drawnItems }
        }).addTo(map);

        let activeLayer = null;
        let hotspotsData = [];
        let currentAnalysis = null;
        let burnPerimeterLayers = [];

        // --- NEURAL NETWORK ANIMATION ---
        function drawNeuralNetwork() {
            const canvas = document.getElementById('neural-canvas');
            if (!canvas) return;
            const ctx = canvas.getContext('2d');
            canvas.width = canvas.offsetWidth;
            canvas.height = canvas.offsetHeight;
            
            const nodes = [];
            for (let i = 0; i < 20; i++) {
                nodes.push({
                    x: Math.random() * canvas.width,
                    y: Math.random() * canvas.height,
                    vx: (Math.random() - 0.5) * 2,
                    vy: (Math.random() - 0.5) * 2
                });
            }
            
            function animate() {
                ctx.clearRect(0, 0, canvas.width, canvas.height);
                ctx.strokeStyle = 'rgba(0, 243, 255, 0.3)';
                ctx.fillStyle = 'rgba(0, 243, 255, 0.5)';
                
                nodes.forEach((node, i) => {
                    node.x += node.vx;
                    node.y += node.vy;
                    if (node.x < 0 || node.x > canvas.width) node.vx *= -1;
                    if (node.y < 0 || node.y > canvas.height) node.vy *= -1;
                    
                    // Draw connections
                    for (let j = i + 1; j < nodes.length; j++) {
                        const dx = nodes[j].x - node.x;
                        const dy = nodes[j].y - node.y;
                        const dist = Math.sqrt(dx*dx + dy*dy);
                        if (dist < 150) {
                            ctx.globalAlpha = 1 - (dist / 150);
                            ctx.beginPath();
                            ctx.moveTo(node.x, node.y);
                            ctx.lineTo(nodes[j].x, nodes[j].y);
                            ctx.stroke();
                        }
                    }
                    ctx.globalAlpha = 1;
                    ctx.beginPath();
                    ctx.arc(node.x, node.y, 3, 0, Math.PI * 2);
                    ctx.fill();
                });
                
                requestAnimationFrame(animate);
            }
            animate();
        }
        drawNeuralNetwork();

        // --- THEME TOGGLE ---
        function toggleTheme() {
            currentTheme = currentTheme === 'dark' ? 'light' : 'dark';
            if (currentTheme === 'light') {
                document.body.classList.add('light-mode');
                document.getElementById('theme-btn').innerHTML = '<i class="fas fa-sun text-yellow-500"></i>';
                showToast('Light Mode Activated - Clean Presentation');
            } else {
                document.body.classList.remove('light-mode');
                document.getElementById('theme-btn').innerHTML = '<i class="fas fa-moon text-gray-300"></i>';
                showToast('Dark Mode Activated - Tactical Display');
            }
            log(`THEME SWITCHED TO ${currentTheme.toUpperCase()}`);
        }

        // --- MAP TYPE TOGGLE ---
        function toggleMapType() {
            if (mapType === 'satellite') {
                map.removeLayer(satelliteLayer);
                map.addLayer(streetLayer);
                mapType = 'street';
                showToast('Street View Enabled - Maximum Clarity');
                log('MAP TYPE: STREET VIEW (OSM)');
            } else {
                map.removeLayer(streetLayer);
                map.addLayer(satelliteLayer);
                mapType = 'satellite';
                showToast('Satellite View Enabled - High Resolution');
                log('MAP TYPE: SATELLITE IMAGERY (ESRI)');
            }
        }

        // --- MOUSE COORDINATES TRACKER ---
        map.on('mousemove', (e) => {
            const lat = e.latlng.lat.toFixed(4);
            const lng = e.latlng.lng.toFixed(4);
            document.getElementById('coordinates').innerText = `LAT: ${lat} LNG: ${lng}`;
        });

        // --- SIDEBAR COLLAPSE ---
        function toggleSidebar() {
            const sidebar = document.getElementById('sidebar');
            sidebar.classList.toggle('collapsed');
            log(sidebar.classList.contains('collapsed') ? 'SIDEBAR COLLAPSED' : 'SIDEBAR EXPANDED');
        }

        // --- GEOCODING / CITY SEARCH ---
        async function searchCity() {
            const city = document.getElementById('city-search').value;
            if (!city) return;
            
            try {
                const res = await fetch(`/api/geocode?city=${city}`);
                const data = await res.json();
                
                // Check if city was found
                if (data.error || data.lat === null || data.lng === null) {
                    showToast(`❌ City "${city}" not found. Check spelling and try again.`);
                    log(`GEOCODING FAILED: ${city} - not in database`);
                    speak(`City ${city} not found. Please try a different city.`);
                    return;
                }
                
                map.flyTo([data.lat, data.lng], 8);
                showToast(`✈️ Flying to ${data.name}...`);
                log(`GEOCODING: ${data.name} [${data.lat}, ${data.lng}]`);
                speak(`Flying to ${data.name}. Initiating automated scan.`);
                
                // Auto-scan this location
                setTimeout(() => {
                    const searchMarker = L.marker([data.lat, data.lng]);
                    const searchBox = L.rectangle([[data.lat - 0.03, data.lng - 0.03], [data.lat + 0.03, data.lng + 0.03]]);
                    activeLayer = searchBox;
                    drawnItems.clearLayers();
                    drawnItems.addLayer(searchBox);
                    document.getElementById('area-display').innerText = '300.00 HA';
                    initiateScan();
                }, 1500);
            } catch (e) {
                showToast('❌ Geocoding failed - please try again');
                log(`GEOCODING ERROR: ${e.message}`);
            }
        }

        // --- TOAST NOTIFICATION ---
        function showToast(msg) {
            const toast = document.createElement('div');
            toast.className = 'toast';
            toast.innerText = msg;
            document.body.appendChild(toast);
            setTimeout(() => {
                toast.style.animation = 'slideUp 0.3s ease-in reverse';
                setTimeout(() => toast.remove(), 300);
            }, 2500);
        }

        // --- PDF EXPORT ---
        function exportPDF() {
            if (!currentAnalysis) {
                showToast('No analysis to export. Run a scan first.');
                return;
            }
            
            const doc = `
            ==========================================
            ECO-SENTINEL v6.0 - ANALYSIS REPORT
            ==========================================
            Generated: ${new Date().toISOString()}
            
            RISK ANALYSIS SUMMARY
            ─────────────────────
            Risk Score: ${(currentAnalysis.risk_score * 100).toFixed(1)}%
            Prediction ID: ${currentAnalysis.prediction_id}
            
            HOTSPOTS DETECTED: ${currentAnalysis.hotspots.length}
            ${currentAnalysis.hotspots.map((h, i) => `
            Hotspot ${i+1}:
              - Coordinates: [${h.lat.toFixed(4)}, ${h.lng.toFixed(4)}]
              - Temperature: ${h.temp}K
              - Confidence: ${(h.confidence * 100).toFixed(1)}%
              - Sensor: ${h.sensor}
              - Vegetation: ${h.vegetation}
              - CO2: ${h.chem.co2} PPM
              - PM2.5: ${h.chem.pm25} µg/m³
            `).join('')}
            
            WEATHER CONDITIONS
            ──────────────────
            Temperature: ${currentAnalysis.weather.temp}°C
            Wind Speed: ${currentAnalysis.weather.wind} km/h
            Humidity: ${currentAnalysis.weather.humidity}%
            
            RECOMMENDATIONS
            ────────────────
            1. Deploy ground crews to identified hotspots
            2. Monitor wind patterns for fire spread prediction
            3. Activate cloud seeding protocols if needed
            4. Coordinate with local emergency services
            
            ==========================================
            Report generated by Eco-Sentinel v6.0
            ==========================================
            `;
            
            const blob = new Blob([doc], {type: 'text/plain'});
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `eco-sentinel-report-${Date.now()}.txt`;
            a.click();
            
            showToast('Report exported successfully!');
            log('PDF EXPORT COMPLETED');
        }

        // --- CRITICAL WILDFIRE HOTSPOTS ---
        async function showCriticalHotspots() {
            try {
                showToast('🔥 Scanning world for critical hotspots...');
                log('CRITICAL HOTSPOTS: Initiating global scan');
                
                const res = await fetch('/api/live-wildfires');
                const data = await res.json();
                
                if (data.wildfires.length === 0) {
                    showToast('No critical hotspots detected worldwide');
                    return;
                }
                
                // Sort by severity/intensity (highest first)
                const criticalFires = data.wildfires.sort((a, b) => (b.intensity || 0) - (a.intensity || 0));
                
                // Calculate bounds to show all critical hotspots
                let minLat = criticalFires[0].lat;
                let maxLat = criticalFires[0].lat;
                let minLng = criticalFires[0].lng;
                let maxLng = criticalFires[0].lng;
                
                criticalFires.forEach((wf) => {
                    minLat = Math.min(minLat, wf.lat);
                    maxLat = Math.max(maxLat, wf.lat);
                    minLng = Math.min(minLng, wf.lng);
                    maxLng = Math.max(maxLng, wf.lng);
                });
                
                // Add padding to the bounds
                const latPadding = (maxLat - minLat) * 0.15;
                const lngPadding = (maxLng - minLng) * 0.15;
                
                const bounds = L.latLngBounds(
                    [minLat - latPadding, minLng - lngPadding],
                    [maxLat + latPadding, maxLng + lngPadding]
                );
                
                // Fit all critical hotspots in view
                map.fitBounds(bounds, { padding: [50, 50] });
                
                // Add hotspot markers with severity indicator
                criticalFires.forEach((wf, index) => {
                    const isCritical = index < 5; // Top 5 are critical
                    const pulseRate = isCritical ? '0.8s' : '1.5s';
                    const glowColor = isCritical ? '#ff0000' : '#ff6400';
                    const glowIntensity = isCritical ? '30px' : '20px';
                    
                    const icon = L.divIcon({
                        className: 'custom-icon',
                        html: `<div style="
                            width: 35px; 
                            height: 35px; 
                            background: radial-gradient(circle, ${glowColor}, rgba(255,0,0,0.3)); 
                            border-radius: 50%; 
                            box-shadow: 0 0 ${glowIntensity} ${glowColor}, 0 0 ${parseFloat(glowIntensity) * 1.5}px rgba(255,0,0,0.8);
                            animation: pulse ${pulseRate} infinite;
                            border: 3px solid ${glowColor};
                            font-weight: bold;
                            display: flex;
                            align-items: center;
                            justify-content: center;
                            color: white;
                            font-size: 14px;
                        \">${isCritical ? '⚠️' : '🔥'}</div>`
                    });
                    
                    const marker = L.marker([wf.lat, wf.lng], { icon: icon });
                    const severity = isCritical ? 'CRITICAL' : 'ACTIVE';
                    marker.bindPopup(`<b>${severity} HOTSPOT</b><br>Lat: ${wf.lat.toFixed(4)}<br>Lng: ${wf.lng.toFixed(4)}`, { className: 'dark-popup' });
                    marker.addTo(map);
                });
                
                showToast(`🌍 Found ${criticalFires.length} active hotspots (${Math.min(5, criticalFires.length)} CRITICAL)`);
                log(`CRITICAL HOTSPOTS: ${criticalFires.length} locations detected, ${Math.min(5, criticalFires.length)} are critical`);
                speak(`Critical hotspots scan complete. Found ${Math.min(5, criticalFires.length)} critical and ${Math.max(0, criticalFires.length - 5)} active hotspots worldwide.`);
            } catch (e) {
                showToast('❌ Hotspots scan failed - please try again');
                log(`CRITICAL HOTSPOTS ERROR: ${e.message}`);
            }
        }


        // --- HANDLERS ---
        map.on(L.Draw.Event.CREATED, (e) => {
            drawnItems.clearLayers();
            activeLayer = e.layer;
            drawnItems.addLayer(activeLayer);
            
            // Calculate accurate area in hectares
            let area = 0;
            if (activeLayer instanceof L.Polygon) {
                const latlngs = activeLayer.getLatLngs()[0];
                area = calculatePolygonArea(latlngs);
            } else if (activeLayer instanceof L.Rectangle) {
                const bounds = activeLayer.getBounds();
                area = calculateRectangleArea(bounds);
            }
            
            document.getElementById('area-display').innerText = area.toFixed(2) + " HA";
            log(`VECTOR ESTABLISHED. AREA: ${area.toFixed(2)} HA`);
            speak(`Target vector established. Area: ${area.toFixed(2)} hectares.`);
        });

        // Haversine formula to calculate area
        function calculatePolygonArea(latlngs) {
            const R = 6371; // Earth radius in km
            let area = 0;
            for (let i = 0; i < latlngs.length; i++) {
                const j = (i + 1) % latlngs.length;
                const lat1 = latlngs[i].lat * Math.PI / 180;
                const lat2 = latlngs[j].lat * Math.PI / 180;
                const dLng = (latlngs[j].lng - latlngs[i].lng) * Math.PI / 180;
                area += Math.sin(lat1) * Math.cos(lat2) * Math.sin(dLng);
                area -= Math.sin(lat2) * Math.cos(lat1) * Math.sin(dLng);
            }
            area = Math.abs(area * R * R / 2);
            return area * 100; // Convert km² to hectares
        }

        function calculateRectangleArea(bounds) {
            const R = 6371; // Earth radius in km
            const lat1 = bounds.getNorth() * Math.PI / 180;
            const lat2 = bounds.getSouth() * Math.PI / 180;
            const dLng = (bounds.getEast() - bounds.getWest()) * Math.PI / 180;
            const a = Math.sin((lat1-lat2)/2) * Math.sin((lat1-lat2)/2) + Math.cos(lat2) * Math.cos(lat1) * Math.sin(dLng/2) * Math.sin(dLng/2);
            const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
            const width = R * c;
            const height = (Math.cos(lat1) + Math.cos(lat2)) / 2 * dLng * R;
            const area = width * height;
            return area * 100; // Convert km² to hectares
        }

        async function initiateScan() {
            if(!activeLayer) { alert("DEFINE TARGET AREA"); return; }
            
            const btn = document.getElementById('scan-btn');
            btn.innerHTML = "SCANNING...";
            btn.disabled = true;
            document.getElementById('map-wrapper').classList.add('scanning');
            
            speak("Scanning protocol initiated. Analyzing thermal signatures.");
            log("SCANNING SURFACE...");
            log("THERMAL IMAGING: ACTIVE");
            log("VEGETATION MAPPING: PROCESSING");
            
            await new Promise(r => setTimeout(r, 2000));

            // Call Backend
            const center = activeLayer.getBounds().getCenter();
            const res = await fetch('/api/analyze', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({center: {lat: center.lat, lng: center.lng}, area_hectares: 500})
            });
            const data = await res.json();
            currentAnalysis = data;
            
            hotspotsData = data.hotspots;
            renderResults(data);
            
            btn.innerHTML = "SCAN COMPLETE";
            btn.disabled = false;
            document.getElementById('map-wrapper').classList.remove('scanning');
            
            // Enable Actions
            document.getElementById('drone-btn').disabled = false;
            document.getElementById('rain-btn').disabled = false;
        }

        function renderResults(data) {
            // Clear previous hotspots and burn perimeters
            map.eachLayer(l => {
                if(l instanceof L.Marker && l !== activeLayer) {
                    map.removeLayer(l);
                }
            });
            
            burnPerimeterLayers.forEach(layer => map.removeLayer(layer));
            burnPerimeterLayers = [];

            // Render Hotspots (Pulsing)
            data.hotspots.forEach((spot, idx) => {
                const icon = L.divIcon({
                    className: 'custom-icon',
                    html: `<div style="width:20px;height:20px;background:radial-gradient(circle, rgba(255,0,0,0.8), rgba(255,0,0,0.2));border-radius:50%;box-shadow:0 0 10px red, 0 0 20px rgba(255,0,0,0.5);animation:pulse 1s infinite"></div>`
                });
                const marker = L.marker([spot.lat, spot.lng], {icon: icon}).addTo(map);
                marker.bindPopup(`
                    <div style="font-size:11px; color:#000;">
                        <b>Hotspot ${idx+1}</b><br/>
                        Temp: ${spot.temp_celsius}°C<br/>
                        Confidence: ${(spot.confidence*100).toFixed(0)}%<br/>
                        Sensor: ${spot.sensor}<br/>
                        Intensity: ${spot.fire_intensity}<br/>
                        Spread: ${spot.spread_rate} km/h<br/>
                        Vegetation: ${spot.vegetation}
                    </div>
                `);
            });

            // Draw wind vectors
            if (data.hotspots.length > 0) {
                const windAngle = Math.random() * 360;
                data.hotspots.slice(0, 5).forEach((spot) => {
                    const icon = L.divIcon({
                        className: 'wind-arrow',
                        html: `<i class="fas fa-arrow-up" style="transform: rotate(${windAngle}deg); font-size: 16px;"></i>`
                    });
                    L.marker([spot.lat, spot.lng], {icon: icon}).addTo(map);
                });
            }

            // Draw 72-hour AI Burn Perimeter Prediction
            if (data.burn_perimeters && data.burn_perimeters.length > 0) {
                const colors = ['rgba(255, 100, 0, 0.3)', 'rgba(255, 150, 0, 0.25)', 'rgba(255, 200, 0, 0.2)'];
                
                data.burn_perimeters.forEach((bp, idx) => {
                    const polygon = L.polygon(bp.perimeter, {
                        color: colors[idx],
                        weight: 2,
                        opacity: 0.7,
                        fillOpacity: 0.1,
                        dashArray: '5, 5'
                    }).addTo(map);
                    
                    burnPerimeterLayers.push(polygon);
                    
                    // Add label
                    const centerLat = bp.perimeter[0][0];
                    const centerLng = bp.perimeter[0][1];
                    const label = L.marker([centerLat + 0.01, centerLng], {
                        icon: L.divIcon({
                            className: 'burn-label',
                            html: `<div style="background: rgba(255,100,0,0.8); color: white; padding: 4px 8px; border-radius: 4px; font-size: 10px; font-weight: bold; white-space: nowrap;">
                                BURN ZONE +${bp.hours}H (${(bp.probability*100).toFixed(0)}%)
                            </div>`
                        })
                    }).addTo(map);
                    
                    burnPerimeterLayers.push(label);
                    log(`BURN PERIMETER +${bp.hours}H: PROBABILITY ${(bp.probability*100).toFixed(0)}%`);
                });
            }

            // Show weather HUD
            document.getElementById('weather-hud').classList.remove('hidden');
            document.getElementById('weather-temp').innerText = data.weather.temp_celsius + '°C';
            document.getElementById('weather-humidity').innerText = data.weather.humidity + '%';
            document.getElementById('weather-wind').innerText = data.weather.wind_kmh + ' km/h';
            document.getElementById('weather-uv').innerText = data.weather.uv_index;
            document.getElementById('weather-aqi').innerText = data.weather.air_quality_index;

            // Show Chem HUD
            document.getElementById('chem-hud').classList.remove('hidden');
            document.getElementById('co2-val').innerText = data.hotspots[0].chem.co2;
            document.getElementById('pm-val').innerText = data.hotspots[0].chem.pm25;
            document.getElementById('co-val').innerText = data.hotspots[0].chem.co;
            document.getElementById('no2-val').innerText = data.hotspots[0].chem.no2;

            // Show prediction HUD
            document.getElementById('prediction-hud').classList.remove('hidden');
            document.getElementById('pred-size').innerText = data.prediction_size_hectares.toFixed(1);
            document.getElementById('pred-velocity').innerText = data.fire_spread_velocity_kmh.toFixed(1);

            // Show sensor info
            if (data.hotspots.length > 0) {
                const first = data.hotspots[0];
                const sensorHUD = document.getElementById('sensor-info');
                sensorHUD.classList.remove('hidden');
                document.getElementById('sensor-details').innerHTML = `
                    <div><span class="text-green-400">SENSOR:</span> ${first.sensor}</div>
                    <div><span class="text-green-400">CONFIDENCE:</span> ${(first.confidence*100).toFixed(1)}%</div>
                    <div><span class="text-green-400">VEGETATION:</span> ${first.vegetation}</div>
                    <div><span class="text-green-400">INTENSITY:</span> ${first.fire_intensity}</div>
                    <div><span class="text-green-400">HOTSPOTS:</span> ${data.hotspots.length}</div>
                    <div><span class="text-green-400">PREDICTION ID:</span> ${data.prediction_id}</div>
                `;
            }

            speak(`Analysis complete. Risk level ${(data.risk_score * 100).toFixed(0)} percent. ${data.hotspots.length} critical hotspots detected. Fire spread velocity ${data.fire_spread_velocity_kmh} kilometers per hour. Seventy-two hour predictive burn perimeter computed.`);
            log("CRITICAL THREAT DETECTED.");
            log(`RISK SCORE: ${(data.risk_score * 100).toFixed(1)}%`);
            log(`HOTSPOTS: ${data.hotspots.length}`);
            log(`WEATHER: ${data.weather.temp_celsius}°C, ${data.weather.wind_kmh} km/h wind, ${data.weather.humidity}% humidity`);
            log(`SPREAD PREDICTION: ${data.prediction_size_hectares} hectares in 24h`);
            log(`FIRE VELOCITY: ${data.fire_spread_velocity_kmh} km/h`);
            log(`AI BURN PERIMETER: 72-HOUR FORECAST COMPUTED`);
        }

        // --- FEATURE IMPLEMENTATIONS ---

        // 1. Time Travel
        function updateTimeProjection(val) {
            if(hotspotsData.length === 0) return;
            const scale = 1 + (val * 0.15);
            map.eachLayer(l => {
                if(l instanceof L.Marker && l._icon && l._icon.querySelector('div')) {
                    l._icon.style.transform = `scale(${scale})`;
                }
            });
            document.getElementById('area-display').innerText = `PROJECTION T+${val}H`;
            log(`TEMPORAL SHIFT: +${val} HOURS`);
        }

        // 2. 3D Holo
        function toggleHolo() {
            document.body.classList.toggle('holo-mode');
            log(document.body.classList.contains('holo-mode') ? "HOLOGRAPHIC MODE ENGAGED" : "HOLOGRAPHIC MODE DISABLED");
            speak(document.body.classList.contains('holo-mode') ? "Holographic display activated." : "Holographic display deactivated.");
        }

        // 3. Drone Swarm with Animated Trails
        function deployDrones() {
            if(!activeLayer) return;
            const center = activeLayer.getBounds().getCenter();
            log("DEPLOYING AUTONOMOUS SWARM...");
            speak("Deploying autonomous drone swarm. Beginning reconnaissance.");
            
            for(let i=0; i<5; i++) {
                setTimeout(() => {
                    const drone = L.marker([center.lat, center.lng], {
                        icon: L.divIcon({
                            html: '<i class="fas fa-fighter-jet text-cyan-400 text-xl" style="filter: drop-shadow(0 0 8px #00f3ff); animation: droneFloat 0.6s ease-in-out infinite;"></i>',
                            className: 'drone-icon'
                        })
                    }).addTo(map);
                    
                    // Animate to random hotspot
                    if (hotspotsData.length > 0) {
                        const target = hotspotsData[i % hotspotsData.length];
                        const startLat = center.lat;
                        const startLng = center.lng;
                        const steps = 100;
                        let currentStep = 0;
                        
                        // Create trail
                        const trailPoints = [];
                        for (let s = 0; s <= steps; s += 10) {
                            const progress = s / steps;
                            const lat = startLat + (target.lat - startLat) * progress;
                            const lng = startLng + (target.lng - startLng) * progress;
                            trailPoints.push([lat, lng]);
                        }
                        
                        const trail = L.polyline(trailPoints, {
                            color: '#00f3ff',
                            weight: 2,
                            opacity: 0.6,
                            dashArray: '5, 5'
                        }).addTo(map);
                        
                        const interval = setInterval(() => {
                            currentStep++;
                            const progress = currentStep / steps;
                            const lat = startLat + (target.lat - startLat) * progress;
                            const lng = startLng + (target.lng - startLng) * progress;
                            drone.setLatLng([lat, lng]);
                            
                            if (currentStep >= steps) {
                                clearInterval(interval);
                                log(`DRONE ${i+1} ARRIVED AT HOTSPOT [${target.lat.toFixed(4)}, ${target.lng.toFixed(4)}]`);
                                
                                // Drone scan pulse at hotspot
                                const scanRadius = L.circle([target.lat, target.lng], {
                                    radius: 500,
                                    color: '#00f3ff',
                                    fillOpacity: 0.1,
                                    weight: 2,
                                    dashArray: '5, 5'
                                }).addTo(map);
                                
                                setTimeout(() => map.removeLayer(scanRadius), 3000);
                            }
                        }, 30);
                    }
                }, i * 400);
            }
        }

        // 4. Voice
        function speak(text) {
            if ('speechSynthesis' in window) {
                const msg = new SpeechSynthesisUtterance(text);
                msg.rate = 1.2;
                msg.pitch = 0.8;
                msg.volume = 0.7;
                window.speechSynthesis.speak(msg);
            }
        }

        // 7. Rain (Cloud Seeding) with Animated Particles
        function activateRain() {
            log("INITIATING CLOUD SEEDING PROTOCOLS...");
            log("RELEASING SILVER IODIDE PAYLOADS");
            speak("Releasing silver iodide payloads. Precipitation simulation engaged.");
            
            const center = activeLayer.getBounds().getCenter();
            
            // Create multiple rain particle effects
            for (let p = 0; p < 8; p++) {
                setTimeout(() => {
                    const randomLat = center.lat + (Math.random() - 0.5) * 0.02;
                    const randomLng = center.lng + (Math.random() - 0.5) * 0.02;
                    
                    // Rain drop marker
                    const rainDrop = L.marker([randomLat, randomLng], {
                        icon: L.divIcon({
                            html: '<i class="fas fa-tint" style="color: #4da6ff; font-size: 20px; filter: drop-shadow(0 0 5px #4da6ff); opacity: 0.8;"></i>'
                        })
                    }).addTo(map);
                    
                    // Expand rain radius
                    let radius = 100;
                    const rainCircle = L.circle([randomLat, randomLng], {
                        radius: radius,
                        color: '#4da6ff',
                        fillOpacity: 0.15,
                        weight: 1
                    }).addTo(map);
                    
                    const expandInterval = setInterval(() => {
                        radius += 50;
                        rainCircle.setRadius(radius);
                        if (radius > 1500) {
                            clearInterval(expandInterval);
                            map.removeLayer(rainDrop);
                            map.removeLayer(rainCircle);
                        }
                    }, 200);
                }, p * 300);
            }
            
            showToast('Cloud Seeding Complete - Fire Suppression Simulated');
            log("CLOUD SEEDING: SUCCESS");
        }

        // 8. Raw Feed
        function toggleRawFeed() {
            document.body.classList.toggle('raw-feed');
            log(document.body.classList.contains('raw-feed') ? "RAW SATELLITE FEED ENGAGED" : "SIGNAL ENCRYPTION ENABLED");
            speak(document.body.classList.contains('raw-feed') ? "Encryption protocols disabled. Raw satellite feed active." : "Encryption protocols enabled. Secure connection restored.");
        }

        // Utils
        function log(msg) {
            const t = document.getElementById('terminal');
            t.innerHTML += `<div>> ${msg}</div>`;
            t.scrollTop = t.scrollHeight;
        }

        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => {
            // Don't trigger shortcuts if user is typing in an input field
            if (document.activeElement.tagName === 'INPUT' || document.activeElement.tagName === 'TEXTAREA') {
                return;
            }
            
            if (e.key === 'h') toggleHolo();
            if (e.key === 'r') toggleRawFeed();
            if (e.key === 'l') toggleTheme();
            if (e.key === 'm') toggleMapType();
        });

        log("ECO-SENTINEL v6.0 ONLINE");
        log("QUANTUM DEFENSE SYSTEMS: ACTIVE");
        log("SATELLITE LINK: ESTABLISHED");

    </script>
</body>
</html>
"""

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8007)

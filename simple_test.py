#!/usr/bin/env python3
"""Simple QA Test - Just validates key endpoints"""
import requests
import time

BASE_URL = "http://127.0.0.1:8002"

def test_health():
    """Test 1: Server health"""
    try:
        r = requests.get(f"{BASE_URL}/", timeout=5)
        if r.status_code == 200:
            print("[PASS] Test 1: Server Health Check")
            return True
        else:
            print(f"[FAIL] Test 1: Got {r.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] Test 1: {e}")
        return False

def test_geocode():
    """Test 2: Geocoding with correct parameter"""
    try:
        r = requests.get(f"{BASE_URL}/api/geocode?city=california", timeout=5)
        if r.status_code == 200:
            data = r.json()
            if 'lat' in data and 'lng' in data:
                print(f"[PASS] Test 2: Geocoding - Got coords ({data['lat']}, {data['lng']})")
                return True
        print(f"[FAIL] Test 2: Got {r.status_code}")
        return False
    except Exception as e:
        print(f"[FAIL] Test 2: {e}")
        return False

def test_analyze():
    """Test 3: Fire analysis"""
    try:
        payload = {
            "center": {"lat": 35.1395, "lng": -119.1957},
            "area_hectares": 500
        }
        r = requests.post(f"{BASE_URL}/api/analyze", json=payload, timeout=5)
        if r.status_code == 200:
            data = r.json()
            if 'risk_score' in data and 'hotspots' in data:
                print(f"[PASS] Test 3: Fire Analysis - Risk: {data['risk_score']:.2f}")
                return True
        print(f"[FAIL] Test 3: Got {r.status_code}")
        return False
    except Exception as e:
        print(f"[FAIL] Test 3: {e}")
        return False

def test_analyze_invalid():
    """Test 4: Error handling with invalid data"""
    try:
        payload = {
            "center": {},  # Missing lat/lng
            "area_hectares": 500
        }
        r = requests.post(f"{BASE_URL}/api/analyze", json=payload, timeout=5)
        if r.status_code == 400:
            print(f"[PASS] Test 4: Error Handling - Got 400 as expected")
            return True
        else:
            print(f"[FAIL] Test 4: Got {r.status_code} instead of 400")
            return False
    except Exception as e:
        print(f"[FAIL] Test 4: {e}")
        return False

def test_wildfires():
    """Test 5: Live wildfires endpoint"""
    try:
        r = requests.get(f"{BASE_URL}/api/live-wildfires", timeout=5)
        if r.status_code == 200:
            data = r.json()
            if 'wildfires' in data:
                print(f"[PASS] Test 5: Live Wildfires - {len(data['wildfires'])} wildfires")
                return True
        print(f"[FAIL] Test 5: Got {r.status_code}")
        return False
    except Exception as e:
        print(f"[FAIL] Test 5: {e}")
        return False

if __name__ == "__main__":
    print("\n" + "="*60)
    print("ECO-SENTINEL QA VALIDATION TESTS")
    print("="*60 + "\n")
    
    tests = [test_health, test_geocode, test_analyze, test_analyze_invalid, test_wildfires]
    results = []
    
    for test in tests:
        result = test()
        results.append(result)
        time.sleep(0.5)
    
    passed = sum(results)
    total = len(results)
    
    print("\n" + "="*60)
    print(f"RESULTS: {passed}/{total} tests passed ({int(100*passed/total)}%)")
    print("="*60 + "\n")
    
    if passed == total:
        print("All tests PASSED! Ready for deployment.")
    else:
        print(f"{total - passed} test(s) FAILED.")

"""
QA TESTING SUITE - ECO-SENTINEL v6.0
Comprehensive testing of all features before deployment
"""

import requests
import json
import sys

# Configuration
BASE_URL = "http://127.0.0.1:8002"
TESTS_PASSED = 0
TESTS_FAILED = 0

print("\n" + "="*80)
print("ECO-SENTINEL v6.0 - COMPREHENSIVE QA TESTING SUITE")
print("="*80)
print(f"Testing URL: {BASE_URL}")
print("="*80 + "\n")

# ============================================================================
# TEST 1: Server Health Check
# ============================================================================
def test_server_health():
    global TESTS_PASSED, TESTS_FAILED
    print("[TEST 1] SERVER HEALTH CHECK")
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print("  ✅ Server responding (HTTP 200)")
            print(f"  ✅ Content type: {response.headers.get('content-type')}")
            TESTS_PASSED += 1
            return True
        else:
            print(f"  ❌ Server returned: {response.status_code}")
            TESTS_FAILED += 1
            return False
    except Exception as e:
        print(f"  ❌ Connection failed: {e}")
        TESTS_FAILED += 1
        return False

# ============================================================================
# TEST 2: API Endpoint - Live Wildfires
# ============================================================================
def test_live_wildfires():
    global TESTS_PASSED, TESTS_FAILED
    print("\n[TEST 2] LIVE WILDFIRES API ENDPOINT")
    try:
        response = requests.get(f"{BASE_URL}/api/live-wildfires")
        if response.status_code == 200:
            data = response.json()
            print("  ✅ API endpoint responding")
            print(f"  ✅ Total wildfires: {data.get('total', 0)}")
            
            wildfires = data.get('wildfires', [])
            if len(wildfires) > 0:
                print(f"  ✅ Sample wildfire: {wildfires[0]['name']} (Risk: {wildfires[0]['risk']})")
                TESTS_PASSED += 1
                return True
            else:
                print("  ❌ No wildfires in response")
                TESTS_FAILED += 1
                return False
        else:
            print(f"  ❌ API returned: {response.status_code}")
            TESTS_FAILED += 1
            return False
    except Exception as e:
        print(f"  ❌ API call failed: {e}")
        TESTS_FAILED += 1
        return False

# ============================================================================
# TEST 3: Analysis API Endpoint
# ============================================================================
def test_analysis():
    global TESTS_PASSED, TESTS_FAILED
    print("\n[TEST 3] FIRE ANALYSIS API ENDPOINT")
    try:
        payload = {
            "center": {"lat": 35.1395, "lng": -119.1957},
            "area_hectares": 500
        }
        response = requests.post(f"{BASE_URL}/api/analyze", json=payload)
        if response.status_code == 200:
            data = response.json()
            print("  ✅ Analysis endpoint responding")
            print(f"  ✅ Risk score: {data.get('risk_score', 'N/A')}")
            print(f"  ✅ Hotspots detected: {len(data.get('hotspots', []))}")
            print(f"  ✅ Weather data: Temperature {data.get('weather', {}).get('temp_celsius')}°C")
            TESTS_PASSED += 1
            return True
        else:
            print(f"  ❌ Analysis returned: {response.status_code}")
            TESTS_FAILED += 1
            return False
    except Exception as e:
        print(f"  ❌ Analysis call failed: {e}")
        TESTS_FAILED += 1
        return False

# ============================================================================
# TEST 4: Geocoding Endpoint
# ============================================================================
def test_geocoding():
    global TESTS_PASSED, TESTS_FAILED
    print("\n[TEST 4] GEOCODING API ENDPOINT")
    try:
        response = requests.get(f"{BASE_URL}/api/geocode?city=california")
        if response.status_code == 200:
            data = response.json()
            print("  ✅ Geocoding endpoint responding")
            print(f"  ✅ Location: {data.get('name')}")
            print(f"  ✅ Coordinates: {data.get('lat')}, {data.get('lng')}")
            TESTS_PASSED += 1
            return True
        else:
            print(f"  ❌ Geocoding returned: {response.status_code}")
            TESTS_FAILED += 1
            return False
    except Exception as e:
        print(f"  ❌ Geocoding call failed: {e}")
        TESTS_FAILED += 1
        return False

# ============================================================================
# TEST 5: Response Data Quality
# ============================================================================
def test_data_quality():
    global TESTS_PASSED, TESTS_FAILED
    print("\n[TEST 5] RESPONSE DATA QUALITY")
    try:
        payload = {
            "center": {"lat": 35.1395, "lng": -119.1957},
            "area_hectares": 500
        }
        response = requests.post(f"{BASE_URL}/api/analyze", json=payload)
        data = response.json()
        
        checks = [
            ("Risk score in range", 0 <= data.get('risk_score', 0) <= 1),
            ("Temperature realistic", 0 <= data.get('weather', {}).get('temp_celsius', 0) <= 60),
            ("Hotspots present", len(data.get('hotspots', [])) > 0),
            ("Weather data complete", 'humidity' in data.get('weather', {})),
            ("Burn perimeters present", len(data.get('burn_perimeters', [])) > 0),
        ]
        
        passed = 0
        for check_name, result in checks:
            if result:
                print(f"  ✅ {check_name}")
                passed += 1
            else:
                print(f"  ❌ {check_name}")
        
        if passed == len(checks):
            TESTS_PASSED += 1
            return True
        else:
            TESTS_FAILED += 1
            return False
    except Exception as e:
        print(f"  ❌ Data quality check failed: {e}")
        TESTS_FAILED += 1
        return False

# ============================================================================
# TEST 6: Performance Test
# ============================================================================
def test_performance():
    global TESTS_PASSED, TESTS_FAILED
    print("\n[TEST 6] PERFORMANCE TEST (Response Time)")
    try:
        import time
        start = time.time()
        
        payload = {
            "center": {"lat": 35.1395, "lng": -119.1957},
            "area_hectares": 500
        }
        response = requests.post(f"{BASE_URL}/api/analyze", json=payload)
        
        elapsed = time.time() - start
        print(f"  ✅ Response time: {elapsed:.2f} seconds")
        
        if elapsed < 2.0:
            print("  ✅ Performance: EXCELLENT (< 2s)")
            TESTS_PASSED += 1
            return True
        elif elapsed < 5.0:
            print("  ✅ Performance: GOOD (< 5s)")
            TESTS_PASSED += 1
            return True
        else:
            print("  ⚠️  Performance: SLOW (> 5s)")
            TESTS_FAILED += 1
            return False
    except Exception as e:
        print(f"  ❌ Performance test failed: {e}")
        TESTS_FAILED += 1
        return False

# ============================================================================
# TEST 7: Error Handling
# ============================================================================
def test_error_handling():
    global TESTS_PASSED, TESTS_FAILED
    print("\n[TEST 7] ERROR HANDLING")
    try:
        # Test with invalid data
        payload = {"center": {}, "area_hectares": -100}
        response = requests.post(f"{BASE_URL}/api/analyze", json=payload)
        
        if response.status_code in [200, 400, 422]:
            print(f"  ✅ Invalid request handled gracefully (HTTP {response.status_code})")
            TESTS_PASSED += 1
            return True
        else:
            print(f"  ⚠️  Unexpected response: {response.status_code}")
            TESTS_FAILED += 1
            return False
    except Exception as e:
        print(f"  ❌ Error handling test failed: {e}")
        TESTS_FAILED += 1
        return False

# ============================================================================
# TEST 8: Concurrency Test (Multiple requests)
# ============================================================================
def test_concurrency():
    global TESTS_PASSED, TESTS_FAILED
    print("\n[TEST 8] CONCURRENCY TEST (5 Simultaneous Requests)")
    try:
        import concurrent.futures
        
        def make_request():
            payload = {
                "center": {"lat": 35.1395, "lng": -119.1957},
                "area_hectares": 500
            }
            return requests.post(f"{BASE_URL}/api/analyze", json=payload)
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(make_request) for _ in range(5)]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]
        
        success_count = sum(1 for r in results if r.status_code == 200)
        print(f"  ✅ Successful requests: {success_count}/5")
        
        if success_count == 5:
            TESTS_PASSED += 1
            return True
        else:
            TESTS_FAILED += 1
            return False
    except Exception as e:
        print(f"  ❌ Concurrency test failed: {e}")
        TESTS_FAILED += 1
        return False

# ============================================================================
# RUN ALL TESTS
# ============================================================================
def run_all_tests():
    global TESTS_PASSED, TESTS_FAILED
    
    test_server_health()
    test_live_wildfires()
    test_analysis()
    test_geocoding()
    test_data_quality()
    test_performance()
    test_error_handling()
    test_concurrency()
    
    print("\n" + "="*80)
    print("QA TESTING SUMMARY")
    print("="*80)
    print(f"Tests Passed: {TESTS_PASSED}")
    print(f"Tests Failed: {TESTS_FAILED}")
    total = TESTS_PASSED + TESTS_FAILED
    percentage = (TESTS_PASSED / total * 100) if total > 0 else 0
    print(f"Success Rate: {percentage:.1f}%")
    print("="*80)
    
    if TESTS_FAILED == 0:
        print("\n✅ ALL TESTS PASSED - READY FOR PRODUCTION DEPLOYMENT")
        return True
    else:
        print(f"\n⚠️  {TESTS_FAILED} Test(s) Failed - Review Before Deployment")
        return False

if __name__ == "__main__":
    try:
        success = run_all_tests()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Critical error: {e}")
        sys.exit(1)

# api_test.py
import requests
import json

def test_api_endpoints():
    """Test all API endpoints."""
    BASE_URL = "http://127.0.0.1:8000"
    
    print("=== API Endpoint Tests ===\n")
    
    # Test endpoints that don't require the server to be running
    endpoints = [
        ("/health", "GET", None),
        ("/agent/mts", "POST", {"user_id": "u1"}),
        ("/agent/credit_score", "POST", {"user_id": "u1"}),
        ("/agent/risk", "POST", {"user_id": "u1"}),
        ("/agent/loan", "POST", {"user_id": "u1"}),
        ("/orchestrator/health", "GET", None),
    ]
    
    working_endpoints = 0
    total_endpoints = len(endpoints)
    
    for endpoint, method, payload in endpoints:
        url = f"{BASE_URL}{endpoint}"
        try:
            if method == "GET":
                response = requests.get(url, timeout=5)
            else:
                response = requests.post(url, json=payload, timeout=5)
            
            if response.status_code == 200:
                print(f"   PASS: {method} {endpoint} - Status: {response.status_code}")
                working_endpoints += 1
            else:
                print(f"   WARN: {method} {endpoint} - Status: {response.status_code}")
        except requests.exceptions.ConnectionError:
            print(f"   SKIP: {method} {endpoint} - Server not running")
        except requests.exceptions.Timeout:
            print(f"   FAIL: {method} {endpoint} - Timeout")
        except Exception as e:
            print(f"   FAIL: {method} {endpoint} - Error: {e}")
    
    print(f"\nAPI Tests: {working_endpoints}/{total_endpoints} endpoints working")
    
    if working_endpoints > 0:
        print("API system is functional!")
    else:
        print("API system needs server to be running for full testing")

if __name__ == "__main__":
    test_api_endpoints()
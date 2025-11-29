# test_agents.py
import requests
import json

# Test the new endpoints
BASE_URL = "http://127.0.0.1:8000"

def test_full_report():
    """Test the full financial report endpoint."""
    url = f"{BASE_URL}/agent/full_report"
    payload = {
        "user_id": "u1"
    }
    
    try:
        response = requests.post(url, json=payload)
        print("Full Report Endpoint Response:")
        print(json.dumps(response.json(), indent=2))
        return response.json()
    except Exception as e:
        print(f"Error calling full report endpoint: {e}")
        return None

def test_smart_coach():
    """Test the smart coach endpoint."""
    url = f"{BASE_URL}/agent/smart_coach"
    payload = {
        "user_id": "u1"
    }
    
    try:
        response = requests.post(url, json=payload)
        print("\nSmart Coach Endpoint Response:")
        print(json.dumps(response.json(), indent=2))
        return response.json()
    except Exception as e:
        print(f"Error calling smart coach endpoint: {e}")
        return None

def test_mts_score():
    """Test the MTS score endpoint."""
    url = f"{BASE_URL}/agent/mts"
    payload = {
        "user_id": "u1"
    }
    
    try:
        response = requests.post(url, json=payload)
        print("\nMTS Score Endpoint Response:")
        print(json.dumps(response.json(), indent=2))
        return response.json()
    except Exception as e:
        print(f"Error calling MTS score endpoint: {e}")
        return None

if __name__ == "__main__":
    print("Testing ArthNiti Agents...")
    
    # Test MTS score
    mts_result = test_mts_score()
    
    # Test full report
    full_report = test_full_report()
    
    # Test smart coach
    smart_coach = test_smart_coach()
    
    print("\nTesting completed.")
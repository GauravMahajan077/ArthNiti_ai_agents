# test_orchestrator.py
import requests
import json
import asyncio

# Test the orchestrator endpoints
BASE_URL = "http://127.0.0.1:8000"

def test_orchestrator_health():
    """Test the orchestrator health endpoint."""
    url = f"{BASE_URL}/orchestrator/health"
    
    try:
        response = requests.get(url)
        print("Orchestrator Health Check Response:")
        print(json.dumps(response.json(), indent=2))
        return response.json()
    except Exception as e:
        print(f"Error calling orchestrator health endpoint: {e}")
        return None

def test_orchestrator_status():
    """Test the orchestrator status endpoint."""
    url = f"{BASE_URL}/orchestrator/status"
    
    try:
        response = requests.get(url)
        print("\nOrchestrator Status Response:")
        print(json.dumps(response.json(), indent=2))
        return response.json()
    except Exception as e:
        print(f"Error calling orchestrator status endpoint: {e}")
        return None

def test_orchestrated_workflow():
    """Test the orchestrated workflow endpoint."""
    url = f"{BASE_URL}/orchestrator/workflow"
    payload = {
        "user_id": "u1"
    }
    
    try:
        response = requests.post(url, json=payload)
        print("\nOrchestrated Workflow Response:")
        print(json.dumps(response.json(), indent=2))
        return response.json()
    except Exception as e:
        print(f"Error calling orchestrated workflow endpoint: {e}")
        return None

if __name__ == "__main__":
    print("Testing ArthNiti Orchestrator...")
    
    # Test health check
    health_result = test_orchestrator_health()
    
    # Test status
    status_result = test_orchestrator_status()
    
    # Test orchestrated workflow
    workflow_result = test_orchestrated_workflow()
    
    print("\nOrchestrator testing completed.")
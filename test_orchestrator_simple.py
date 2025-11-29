# test_orchestrator_simple.py
import asyncio
import pandas as pd
from src.agents.orchestrator import Orchestrator
from src.cli import load_input

async def test_orchestrator():
    """Test the orchestrator functionality."""
    print("Testing Orchestrator...")
    
    # Initialize orchestrator
    orchestrator = Orchestrator()
    init_result = await orchestrator.initialize_system("data/users.csv", "data/transactions.csv", "data/loans.csv")
    print(f"Initialization result: {init_result}")
    
    # Run health checks
    health_result = await orchestrator.run_health_checks()
    print(f"Health check result: {health_result}")
    
    # Load test data
    users, tx, loans = load_input("data/users.csv", "data/transactions.csv", "data/loans.csv")
    
    # Run orchestrated workflow for user u1
    workflow_result = await orchestrator.orchestrate_user_workflow("u1", users, tx, loans)
    print(f"Workflow result: {workflow_result}")
    
    # Get system status
    status_result = await orchestrator.get_system_status()
    print(f"Status result: {status_result}")

if __name__ == "__main__":
    asyncio.run(test_orchestrator())
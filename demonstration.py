# demonstration.py
"""
Complete workflow demonstration of the ArthNiti Financial Scoring System
"""

import asyncio
import pandas as pd
from src.cli import load_input
from src.agents.orchestrator import Orchestrator
from src.agents.data_agent import DataAgent
from src.agents.smart_coach import SmartCoach

def run_complete_demonstration():
    """Demonstrate the complete ArthNiti workflow."""
    print("=" * 60)
    print("ARTHNITI FINANCIAL SCORING SYSTEM DEMONSTRATION")
    print("=" * 60)
    
    # Step 1: Load Data
    print("\n1. LOADING FINANCIAL DATA...")
    users, tx, loans = load_input("data/users.csv", "data/transactions.csv", "data/loans.csv")
    print(f"   Loaded {len(users)} users, {len(tx)} transactions, {len(loans)} loan products")
    
    # Step 2: Select a user for demonstration
    user_id = "u1"
    user_row = users[users['user_id'] == 'ef7d54dc-a660-463e-bc43-820d07b213a9'].iloc[0]
    print(f"\n2. SELECTING USER: {user_row['full_name']}")
    print(f"   Monthly Income: Rs. {user_row['monthly_income']:,}")
    print(f"   User ID: {user_id}")
    
    # Step 3: Run Orchestrated Workflow
    print("\n3. RUNNING ORCHESTRATED WORKFLOW...")
    orchestrator = Orchestrator()
    
    # Initialize system
    init_result = asyncio.run(orchestrator.initialize_system("data/users.csv", "data/transactions.csv", "data/loans.csv"))
    print("   System initialized successfully")
    
    # Execute complete workflow
    workflow_result = asyncio.run(orchestrator.orchestrate_user_workflow(user_id, users, tx, loans))
    print(f"   Workflow completed in {workflow_result['total_duration_seconds']} seconds")
    
    # Step 4: Display Results
    print("\n4. FINANCIAL HEALTH ASSESSMENT RESULTS")
    print("-" * 40)
    
    financial_health = workflow_result['user_data']['financial_health']
    coaching = workflow_result['coaching']
    
    # MTS Score
    mts_score = financial_health['mts_score']['value']
    print(f"   MTS Score: {mts_score}/100")
    
    # Credit Score
    credit_score = financial_health['credit_score']['score']
    print(f"   Credit Score: {credit_score}/850")
    
    # Risk Level
    risk_data = financial_health['risk_assessment']
    if 'risk_level' in risk_data:
        risk_level = risk_data['risk_level']
        print(f"   Risk Level: {risk_level}")
    else:
        print("   Risk Level: Data unavailable")
    
    # Recommended Loan
    recommendations = financial_health.get('recommendations', {})
    loan_recommendation = recommendations.get('loan', {})
    if loan_recommendation.get('found', False):
        best_loan = loan_recommendation['best']
        print(f"   Recommended Loan: {best_loan['loan_type']} from {best_loan['lender']}")
        print(f"   Loan Amount: Rs. {best_loan['principal']:,.0f}")
        print(f"   Interest Rate: {best_loan['rate']}%")
    else:
        print("   Recommended Loan: No suitable loan found")
    
    # Step 5: Smart Coaching
    print("\n5. PERSONALIZED FINANCIAL COACHING")
    print("-" * 40)
    print(f"   Overall Wellness Score: {coaching.get('overall_score', 'N/A')}/100")
    
    print("\n   Key Insights:")
    insights = coaching.get('insights', [])
    for i, insight in enumerate(insights, 1):
        print(f"   {i}. {insight}")
    
    print("\n   Recommended Actions:")
    recommendations = coaching.get('recommendations', [])
    for i, recommendation in enumerate(recommendations[:5], 1):
        print(f"   {i}. {recommendation}")
    
    print("\n   Action Plan:")
    action_plan = coaching.get('action_plan', [])
    for i, action in enumerate(action_plan, 1):
        print(f"   {i}. [{action.get('priority', 'N/A').upper()}] {action.get('action', 'N/A')}")
        print(f"      {action.get('description', 'N/A')} ({action.get('timeframe', 'N/A')})")
    
    # Step 6: System Health
    print("\n6. SYSTEM HEALTH STATUS")
    print("-" * 40)
    health_result = asyncio.run(orchestrator.run_health_checks())
    print(f"   Overall System Status: {health_result['system_health']['status']}")
    print(f"   Agent Health: {health_result['agent_health']['status']}")
    
    print("\n" + "=" * 60)
    print("DEMONSTRATION COMPLETED SUCCESSFULLY!")
    print("=" * 60)

if __name__ == "__main__":
    run_complete_demonstration()
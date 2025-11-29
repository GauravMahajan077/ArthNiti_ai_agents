# system_check.py
import asyncio
import pandas as pd
from src.cli import load_input
from src.agents.orchestrator import Orchestrator
from src.agents.data_agent import DataAgent
from src.agents.smart_coach import SmartCoach
from src.agents.mts_score import get_mts_score
from src.agents.credit_score import compute_credit_score
from src.agents.risk_agent import assess_risk
from src.agents.loan_agent import pick_best_loan

def test_all_components():
    """Comprehensive test of all system components."""
    print("=== ArthNiti System Check ===\n")
    
    # 1. Test data loading
    print("1. Testing data loading...")
    try:
        users, tx, loans = load_input("data/users.csv", "data/transactions.csv", "data/loans.csv")
        print(f"   PASS: Loaded {len(users)} users, {len(tx)} transactions, {len(loans)} loans")
    except Exception as e:
        print(f"   FAIL: Data loading failed: {e}")
        return False
    
    # 2. Test individual agents
    print("\n2. Testing individual agents...")
    
    # Test with user u1
    user_row = users[users['user_id'] == 'ef7d54dc-a660-463e-bc43-820d07b213a9'].iloc[0]
    user_txs = tx[tx['user_id'] == user_row['user_id']].copy()
    monthly_income = float(user_row.get('monthly_income') or 0)
    
    # MTS Score
    try:
        mts_result = get_mts_score(user_row, user_txs)
        print(f"   PASS: MTS Score: {mts_result.get('value')}")
    except Exception as e:
        print(f"   FAIL: MTS Score failed: {e}")
        return False
    
    # Credit Score
    try:
        credit_result = compute_credit_score(user_txs, monthly_income)
        print(f"   PASS: Credit Score: {credit_result['score']}")
    except Exception as e:
        print(f"   FAIL: Credit Score failed: {e}")
        return False
    
    # Risk Assessment
    try:
        risk_result = assess_risk(credit_result['score'], user_txs)
        print(f"   PASS: Risk Assessment: {risk_result['risk_level']}")
    except Exception as e:
        print(f"   FAIL: Risk Assessment failed: {e}")
        return False
    
    # Loan Recommendation
    try:
        profile = {
            "score": credit_result['score'],
            "monthly_income": monthly_income,
            "txs_df": user_txs,
            "mts_score": mts_result.get('value')
        }
        loan_result = pick_best_loan(profile, loans)
        if loan_result['found']:
            print(f"   PASS: Loan Recommendation: {loan_result['best']['loan_type']}")
        else:
            print(f"   PASS: Loan Recommendation: No suitable loans found")
    except Exception as e:
        print(f"   FAIL: Loan Recommendation failed: {e}")
        return False
    
    # 3. Test Data Agent
    print("\n3. Testing Data Agent...")
    try:
        data_agent = DataAgent()
        full_report = data_agent.collect_user_data('u1', users, tx, loans)
        print("   PASS: Data Agent: Successfully generated consolidated report")
    except Exception as e:
        print(f"   FAIL: Data Agent failed: {e}")
        return False
    
    # 4. Test Smart Coach
    print("\n4. Testing Smart Coach...")
    try:
        smart_coach = SmartCoach()
        coaching = smart_coach.process_user_data(full_report)
        print("   PASS: Smart Coach: Successfully generated coaching")
        print(f"   PASS: Overall Wellness Score: {coaching['overall_score']}")
    except Exception as e:
        print(f"   FAIL: Smart Coach failed: {e}")
        return False
    
    # 5. Test Orchestrator
    print("\n5. Testing Orchestrator...")
    try:
        orchestrator = Orchestrator()
        init_result = asyncio.run(orchestrator.initialize_system("data/users.csv", "data/transactions.csv", "data/loans.csv"))
        print("   PASS: Orchestrator: Initialization successful")
        
        health_result = asyncio.run(orchestrator.run_health_checks())
        print(f"   PASS: Orchestrator: Health check completed (Status: {health_result['system_health']['status']})")
        
        workflow_result = asyncio.run(orchestrator.orchestrate_user_workflow("u1", users, tx, loans))
        print(f"   PASS: Orchestrator: Workflow completed in {workflow_result['total_duration_seconds']} seconds")
    except Exception as e:
        print(f"   FAIL: Orchestrator failed: {e}")
        return False
    
    print("\n=== All System Components Working Properly ===")
    return True

if __name__ == "__main__":
    test_all_components()
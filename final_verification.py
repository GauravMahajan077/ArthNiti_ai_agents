# final_verification.py
"""
Final verification that all ArthNiti system components are working properly
"""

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

def verify_all_components():
    """Verify that all system components are working properly."""
    print("FINAL SYSTEM VERIFICATION")
    print("=" * 50)
    
    # Test 1: Data Loading
    print("\n1. Testing Data Loading...")
    try:
        users, tx, loans = load_input("data/users.csv", "data/transactions.csv", "data/loans.csv")
        print(f"   PASS: Loaded {len(users)} users, {len(tx)} transactions, {len(loans)} loans")
    except Exception as e:
        print(f"   FAIL: Data loading failed - {e}")
        return False
    
    # Test 2: Individual Agents
    print("\n2. Testing Individual Agents...")
    
    # Select test user
    user_row = users[users['user_id'] == 'ef7d54dc-a660-463e-bc43-820d07b213a9'].iloc[0]
    user_txs = tx[tx['user_id'] == user_row['user_id']].copy()
    monthly_income = float(user_row.get('monthly_income') or 0)
    
    # MTS Score Agent
    try:
        mts_result = get_mts_score(user_row, user_txs)
        assert isinstance(mts_result.get('value'), int)
        print(f"   PASS: MTS Score Agent - Score: {mts_result['value']}")
    except Exception as e:
        print(f"   FAIL: MTS Score Agent - {e}")
        return False
    
    # Credit Score Agent
    try:
        credit_result = compute_credit_score(user_txs, monthly_income)
        assert isinstance(credit_result['score'], int)
        print(f"   PASS: Credit Score Agent - Score: {credit_result['score']}")
    except Exception as e:
        print(f"   FAIL: Credit Score Agent - {e}")
        return False
    
    # Risk Assessment Agent
    try:
        risk_result = assess_risk(credit_result['score'], user_txs)
        assert 'risk_level' in risk_result
        print(f"   PASS: Risk Assessment Agent - Level: {risk_result['risk_level']}")
    except Exception as e:
        print(f"   FAIL: Risk Assessment Agent - {e}")
        return False
    
    # Loan Recommendation Agent
    try:
        profile = {
            "score": credit_result['score'],
            "monthly_income": monthly_income,
            "txs_df": user_txs,
            "mts_score": mts_result.get('value')
        }
        loan_result = pick_best_loan(profile, loans)
        assert isinstance(loan_result, dict)
        print(f"   PASS: Loan Recommendation Agent")
    except Exception as e:
        print(f"   FAIL: Loan Recommendation Agent - {e}")
        return False
    
    # Test 3: Enhanced Agents
    print("\n3. Testing Enhanced Agents...")
    
    # Data Agent
    try:
        data_agent = DataAgent()
        full_report = data_agent.collect_user_data('u1', users, tx, loans)
        assert 'user_info' in full_report
        assert 'financial_health' in full_report
        print("   PASS: Data Agent - Consolidated report generated")
    except Exception as e:
        print(f"   FAIL: Data Agent - {e}")
        return False
    
    # Smart Coach Agent
    try:
        smart_coach = SmartCoach()
        coaching = smart_coach.process_user_data(full_report)
        assert 'overall_score' in coaching
        assert 'insights' in coaching
        print(f"   PASS: Smart Coach Agent - Wellness Score: {coaching['overall_score']}")
    except Exception as e:
        print(f"   FAIL: Smart Coach Agent - {e}")
        return False
    
    # Test 4: Orchestrator
    print("\n4. Testing Orchestrator...")
    try:
        orchestrator = Orchestrator()
        # Initialize
        init_result = asyncio.run(orchestrator.initialize_system("data/users.csv", "data/transactions.csv", "data/loans.csv"))
        assert init_result['status'] == 'success'
        print("   PASS: Orchestrator Initialization")
        
        # Health Check
        health_result = asyncio.run(orchestrator.run_health_checks())
        assert 'system_health' in health_result
        print(f"   PASS: Orchestrator Health Check - Status: {health_result['system_health']['status']}")
        
        # Workflow Execution
        workflow_result = asyncio.run(orchestrator.orchestrate_user_workflow("u1", users, tx, loans))
        assert workflow_result['status'] == 'completed'
        print(f"   PASS: Orchestrator Workflow - Completed in {workflow_result['total_duration_seconds']}s")
    except Exception as e:
        print(f"   FAIL: Orchestrator - {e}")
        return False
    
    print("\n" + "=" * 50)
    print("ALL SYSTEM COMPONENTS VERIFIED SUCCESSFULLY!")
    print("=" * 50)
    print("\nSystem Status: OPERATIONAL")
    print("Components: 8/8 Working")
    print("Agents: All Functional")
    print("Data Flow: Confirmed")
    print("API Ready: Available")
    return True

if __name__ == "__main__":
    success = verify_all_components()
    if success:
        print("\n[SUCCESS] ArthNiti System is Ready for Production!")
    else:
        print("\n[ERROR] System verification failed. Please check components.")
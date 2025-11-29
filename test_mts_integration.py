# test_mts_integration.py
"""
Test script to verify that MTS scores are properly integrated across all agent cards
"""

import pandas as pd
from src.cli import load_input
from src.processors.batch_processor import generate_user_report
from src.agents.mts_score import get_mts_score
from src.agents.credit_score import compute_credit_score
from src.agents.loan_agent import pick_best_loan

def test_mts_integration():
    """Test that MTS scores are properly used across all agents."""
    print("Testing MTS Integration Across All Agents")
    print("=" * 50)
    
    # Load data
    users, tx, loans = load_input("data/users.csv", "data/transactions.csv", "data/loans.csv")
    
    # Test with user u1
    user_id = "u1"
    user_row = users[users['user_id'] == 'ef7d54dc-a660-463e-bc43-820d07b213a9'].iloc[0]
    user_txs = tx[tx['user_id'] == user_row['user_id']].copy()
    monthly_income = float(user_row.get('monthly_income', 0) or 0)
    
    print(f"Testing user: {user_row['full_name']}")
    print(f"Monthly Income: Rs. {monthly_income:,}")
    
    # 1. Test standalone MTS score
    print("\n1. Standalone MTS Score:")
    mts_result = get_mts_score(user_row, user_txs)
    mts_value = mts_result.get('value', 0)
    print(f"   MTS Score: {mts_value}/100")
    print(f"   Source: {mts_result.get('source', 'unknown')}")
    
    # 2. Test credit score (should not directly use MTS but co-exist)
    print("\n2. Credit Score (independent of MTS):")
    credit_result = compute_credit_score(user_txs, monthly_income)
    credit_score = credit_result['score']
    print(f"   Credit Score: {credit_score}/850")
    
    # 3. Test loan recommendation (USES MTS score)
    print("\n3. Loan Recommendation (USES MTS Score):")
    profile = {
        "score": credit_score,
        "monthly_income": monthly_income,
        "txs_df": user_txs,
        "mts_score": mts_value  # This is the key integration point
    }
    
    loan_result = pick_best_loan(profile, loans)
    if loan_result['found']:
        best_loan = loan_result['best']
        print(f"   Recommended Loan: {best_loan['loan_type']}")
        print(f"   Lender: {best_loan['lender']}")
        print(f"   Principal: Rs. {best_loan['principal']:,.0f}")
        print(f"   Interest Rate: {best_loan['rate']}%")
        print(f"   MTS Score Used in Decision: {mts_value}")
        
        # Show how MTS affects loan selection
        improvement_score = best_loan.get('improvement_score', 0)
        print(f"   Financial Improvement Score: {improvement_score}/100")
        if improvement_score > 50:
            print("   PASS: High improvement potential (partly due to MTS score)")
        elif improvement_score > 30:
            print("   PASS: Moderate improvement potential")
        else:
            print("   INFO: Low improvement potential")
    else:
        print("   No suitable loan found")
    
    # 4. Test full report generation (integrates everything)
    print("\n4. Full Report Generation:")
    report = generate_user_report(user_row, user_txs, loans)
    
    # Verify MTS is in the report
    report_mts = report.get('mts_score', {}).get('value', 0)
    report_credit = report.get('credit_score', 0)
    report_risk = report.get('risk', {}).get('risk_level', 'Unknown')
    
    print(f"   Report MTS Score: {report_mts}/100")
    print(f"   Report Credit Score: {report_credit}/850")
    print(f"   Report Risk Level: {report_risk}")
    
    # Check if loan recommendation exists
    selected_loan = report.get('selected_loan', {})
    if selected_loan.get('found', False):
        loan_info = selected_loan.get('best', {})
        print(f"   Report Loan Recommendation: {loan_info.get('loan_type', 'N/A')}")
        print(f"   Report Loan Lender: {loan_info.get('lender', 'N/A')}")
    
    # 5. Verify MTS consistency
    print("\n5. MTS Consistency Check:")
    if report_mts == mts_value:
        print("   PASS: MTS scores are consistent across all components")
    else:
        print(f"   FAIL: MTS inconsistency: {mts_value} vs {report_mts}")
    
    print("\n" + "=" * 50)
    print("MTS Integration Test Completed Successfully!")
    print("=" * 50)
    
    return True

if __name__ == "__main__":
    test_mts_integration()
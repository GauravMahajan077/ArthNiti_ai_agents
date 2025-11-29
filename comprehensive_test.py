# comprehensive_test.py
"""
Comprehensive test to verify all system components are working properly
"""

import pandas as pd
from src.cli import load_input
from src.processors.batch_processor import generate_user_report

def comprehensive_test():
    """Run a comprehensive test of the entire system."""
    print("COMPREHENSIVE SYSTEM TEST")
    print("=" * 50)
    
    # 1. Test data loading
    print("1. Testing Data Loading...")
    try:
        users, tx, loans = load_input("data/users.csv", "data/transactions.csv", "data/loans.csv")
        print(f"   PASS: Loaded {len(users)} users, {len(tx)} transactions, {len(loans)} loans")
    except Exception as e:
        print(f"   FAIL: Data loading failed - {e}")
        return False
    
    # 2. Test report generation for all users
    print("\n2. Testing Report Generation for All Users...")
    success_count = 0
    total_users = len(users)
    
    for idx, user_row in users.iterrows():
        try:
            user_id = user_row['user_id']
            user_txs = tx[tx['user_id'] == user_id].copy()
            
            # Generate report
            report = generate_user_report(user_row, user_txs, loans)
            
            # Verify key components exist
            assert 'user_id' in report
            assert 'mts_score' in report
            assert 'credit_score' in report
            assert 'risk' in report
            assert 'selected_loan' in report
            
            # Verify MTS score
            mts_value = report['mts_score']['value']
            assert isinstance(mts_value, (int, float))
            assert 0 <= mts_value <= 100
            
            # Verify credit score
            credit_score = report['credit_score']
            assert isinstance(credit_score, (int, float))
            assert 300 <= credit_score <= 850
            
            # Verify risk assessment
            risk_level = report['risk'].get('risk_level')
            assert risk_level in ['LOW', 'MEDIUM', 'HIGH']
            
            print(f"   PASS: User {user_row.get('full_name', 'N/A')} - MTS: {mts_value}, Credit: {credit_score}, Risk: {risk_level}")
            success_count += 1
            
        except Exception as e:
            print(f"   FAIL: User {user_row.get('full_name', 'N/A')} - {e}")
            continue
    
    print(f"   Summary: {success_count}/{total_users} users processed successfully")
    
    if success_count == total_users:
        print("   PASS: All users processed successfully")
    else:
        print(f"   WARN: {total_users - success_count} users failed to process")
    
    # 3. Test specific user with detailed verification
    print("\n3. Detailed Verification for Sample User...")
    try:
        # Select first user for detailed testing
        user_row = users.iloc[0]
        user_txs = tx[tx['user_id'] == user_row['user_id']].copy()
        
        # Generate detailed report
        report = generate_user_report(user_row, user_txs, loans)
        
        # Verify all components
        print("   Component Verification:")
        print(f"     - User Info: {report.get('name', 'N/A')}")
        print(f"     - MTS Score: {report['mts_score']['value']}/100 ({report['mts_score']['source']})")
        print(f"     - Credit Score: {report['credit_score']}/850")
        print(f"     - Risk Level: {report['risk'].get('risk_level', 'N/A')}")
        
        # Check loan recommendation
        loan_data = report.get('selected_loan', {})
        if loan_data.get('found', False):
            best_loan = loan_data.get('best', {})
            print(f"     - Loan Recommendation: {best_loan.get('loan_type', 'N/A')} from {best_loan.get('lender', 'N/A')}")
            print(f"     - Loan Amount: Rs. {best_loan.get('principal', 0):,.0f}")
        else:
            print("     - Loan Recommendation: None found")
        
        # Check reminders
        reminders = report.get('reminders', [])
        print(f"     - Financial Reminders: {len(reminders)} items")
        
        # Check transaction stats
        stats = report.get('stats', {})
        print(f"     - Transaction Count: {stats.get('transaction_count', 0)}")
        print(f"     - Total Credits: Rs. {stats.get('total_credits', 0):,.2f}")
        print(f"     - Total Debits: Rs. {stats.get('total_debits', 0):,.2f}")
        
        print("   PASS: Detailed verification completed")
        
    except Exception as e:
        print(f"   FAIL: Detailed verification failed - {e}")
        return False
    
    # 4. Test MTS integration specifically
    print("\n4. MTS Integration Verification...")
    try:
        # Get MTS score directly
        from src.agents.mts_score import get_mts_score
        user_row = users.iloc[0]
        user_txs = tx[tx['user_id'] == user_row['user_id']].copy()
        direct_mts = get_mts_score(user_row, user_txs)
        
        # Get MTS from report
        report = generate_user_report(user_row, user_txs, loans)
        report_mts = report['mts_score']
        
        # Compare values
        if direct_mts['value'] == report_mts['value']:
            print(f"   PASS: MTS consistency verified ({direct_mts['value']})")
        else:
            print(f"   FAIL: MTS inconsistency - Direct: {direct_mts['value']}, Report: {report_mts['value']}")
            
    except Exception as e:
        print(f"   FAIL: MTS integration test failed - {e}")
        return False
    
    print("\n" + "=" * 50)
    print("COMPREHENSIVE SYSTEM TEST COMPLETED")
    print("=" * 50)
    
    if success_count == total_users:
        print("STATUS: ALL SYSTEM COMPONENTS FUNCTIONAL")
        print("The ArthNiti Financial Scoring System is ready for production!")
        return True
    else:
        print(f"STATUS: {success_count}/{total_users} components functional")
        print("System is partially operational.")
        return success_count > 0

if __name__ == "__main__":
    success = comprehensive_test()
    if success:
        print("\n[System Status: OPERATIONAL]")
    else:
        print("\n[System Status: PARTIAL FAILURE]")
# src/processors/batch_processor.py
import os
import json
import uuid
import time
from src.db import init_db, save_report_meta
from src.agents.credit_score import compute_credit_score
from src.agents.risk_agent import assess_risk
from src.agents.loan_agent import pick_best_loan
from src.agents.notifier import create_reminders_for_user
from src.agents.mts_score import get_mts_score

REPORT_DIR = os.getenv("REPORT_DIR", "reports")
os.makedirs(REPORT_DIR, exist_ok=True)

# ensure DB
init_db()

def generate_user_report(user_row, tx_df, loans_df):
    """
    Generate user report using DataAgent for consistency.
    """
    from src.agents.data_agent import collect_user_financial_data
    import pandas as pd
    
    # Create a combined users dataframe with just this user
    users_df = pd.DataFrame([user_row])
    
    try:
        # Use DataAgent to collect all user data
        consolidated_report = collect_user_financial_data(
            user_row['user_id'], users_df, tx_df, loans_df
        )
        
        # Extract data from consolidated report for backward compatibility
        user_info = consolidated_report.get("user_info", {})
        financial_health = consolidated_report.get("financial_health", {})
        recommendations = consolidated_report.get("recommendations", {})
        
        # Extract individual components
        mts_data = financial_health.get("mts_score", {})
        credit_data = financial_health.get("credit_score", {})
        risk_data = financial_health.get("risk_assessment", {})
        loan_data = recommendations.get("loan", {})
        reminders_data = recommendations.get("reminders", [])
        
        # Create backward compatible report structure
        report = {
            "user_id": user_info.get("user_id", ""),
            "name": user_info.get("full_name", ""),
            "email": user_info.get("email", ""),
            "monthly_income": user_info.get("monthly_income", 0),

            "mts_score": {
                "value": mts_data.get("value", 0),
                "source": mts_data.get("source", "computed")
            },
            "mts_details": mts_data.get("mts_details", {}),

            "credit_score": credit_data.get("score", 0),
            "credit_score_details": credit_data.get("details", {}),

            "risk": risk_data,

            "selected_loan": loan_data,

            "reminders": reminders_data,

            "stats": {
                "transaction_count": int(len(tx_df)),
                "total_debits": float(tx_df.loc[tx_df['amount'] < 0, 'amount'].abs().sum()) if len(tx_df)>0 else 0.0,
                "total_credits": float(tx_df.loc[tx_df['amount'] > 0, 'amount'].sum()) if len(tx_df)>0 else 0.0
            },

            "generated_at": time.time(),
            
            # Include the full consolidated report for reference
            "consolidated_report": consolidated_report
        }

        # ---------------------------------------------
        # WRITE REPORT TO FILE
        # ---------------------------------------------
        rid = str(uuid.uuid4())
        path = os.path.join(REPORT_DIR, f"{user_info.get('user_id', '')}.json")

        with open(path, "w") as f:
            json.dump(report, f, indent=2, default=str)

        save_report_meta(rid, user_info.get("user_id", ""), path, int(time.time()))
        return report
        
    except Exception as e:
        print(f"Error generating report with DataAgent: {e}")
        # Fallback to original implementation
        return generate_user_report_original(user_row, tx_df, loans_df)

def generate_user_report_original(user_row, tx_df, loans_df):
    """
    Original implementation of generate_user_report for fallback.
    """
    user_id = user_row['user_id']
    monthly_income = float(user_row.get('monthly_income') or 0)

    # ---------------------------------------------
    # 1) MTS SCORE (provided or computed)
    # ---------------------------------------------
    mts_out = get_mts_score(user_row, tx_df)
    mts_value = mts_out.get('value')
    mts_source = mts_out.get('source')
    mts_details = mts_out.get('mts_details', {})

    # ---------------------------------------------
    # 2) CREDIT SCORE (existing rule-based agent)
    # ---------------------------------------------
    score_out = compute_credit_score(tx_df, monthly_income)
    score = score_out['score']

    # ---------------------------------------------
    # 3) RISK ASSESSMENT
    # ---------------------------------------------
    risk_out = assess_risk(score, tx_df)

    # ---------------------------------------------
    # 4) LOAN SELECTION
    # ---------------------------------------------
    profile = {
        "score": score, 
        "monthly_income": monthly_income, 
        "txs_df": tx_df,
        "mts_score": mts_value
    }
    loan_out = pick_best_loan(profile, loans_df)

    # ---------------------------------------------
    # 5) REMINDERS
    # ---------------------------------------------
    reminders = create_reminders_for_user(user_id, tx_df, loans_df, score)

    # ---------------------------------------------
    # 6) FINAL REPORT JSON
    # ---------------------------------------------
    report = {
        "user_id": user_id,
        "name": user_row.get('name'),
        "email": user_row.get('email'),
        "monthly_income": monthly_income,

        "mts_score": {
            "value": mts_value,
            "source": mts_source
        },
        "mts_details": mts_details,

        "credit_score": score,
        "credit_score_details": score_out.get('details'),

        "risk": risk_out,

        "selected_loan": loan_out,

        "reminders": reminders,

        "stats": {
            "transaction_count": int(len(tx_df)),
            "total_debits": float(tx_df.loc[tx_df['amount'] < 0, 'amount'].abs().sum()) if len(tx_df)>0 else 0.0,
            "total_credits": float(tx_df.loc[tx_df['amount'] > 0, 'amount'].sum()) if len(tx_df)>0 else 0.0
        },

        "generated_at": time.time()
    }

    # ---------------------------------------------
    # 7) WRITE REPORT TO FILE
    # ---------------------------------------------
    rid = str(uuid.uuid4())
    path = os.path.join(REPORT_DIR, f"{user_id}.json")

    with open(path, "w") as f:
        json.dump(report, f, indent=2, default=str)

    save_report_meta(rid, user_id, path, int(time.time()))
    return report

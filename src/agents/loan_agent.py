# src/agents/loan_agent.py
import numpy as np
import pandas as pd
from typing import Dict
from src.utils_finance import monthly_emi

def pick_best_loan(user_profile: Dict, loans_df: pd.DataFrame):
    """
    Returns the best loan match for user_profile with focus on financial improvement.
    """
    score = int(user_profile.get('score', 500))
    income = float(user_profile.get('monthly_income', 0) or 0)
    txs = user_profile.get('txs_df', pd.DataFrame())
    mts_score = user_profile.get('mts_score', 50)  # MTS score if available

    # estimate need (heuristic): 6 months of avg monthly debits, bounded
    try:
        if len(txs) > 0:
            monthly_debits = txs.set_index('date').resample('M')['amount'].apply(lambda s: s[s < 0].abs().sum())
            avg_monthly_debit = float(monthly_debits.mean() or 0)
        else:
            avg_monthly_debit = 0
    except Exception:
        avg_monthly_debit = 0

    need = int(max(50000, min(500000, (avg_monthly_debit or 10000) * 6)))

    loans = loans_df.copy()
    # ensure numeric columns exist
    for col in ['amount_min','amount_max','annual_rate','tenure_months','min_score','fees']:
        if col not in loans.columns:
            loans[col] = np.nan

    eligible = loans[
        (loans['min_score'].fillna(0) <= score) &
        (loans['amount_max'].fillna(1e12) >= need) &
        (loans['amount_min'].fillna(0) <= need)
    ].copy()

    if eligible.empty:
        eligible = loans[(loans['amount_max'].fillna(1e12) >= need)].copy()

    if eligible.empty:
        return {"found": False, "reason": "No eligible loans found for estimated need.", "need_estimate": need}

    rows = []
    for _, r in eligible.iterrows():
        principal = float(min(max(float(r.get('amount_min') or need), need), float(r.get('amount_max') or need)))
        rate = float(r.get('annual_rate') or 999.0)
        tenure = int(r.get('tenure_months') or 12)
        fees = float(r.get('fees') or 0.0)
        emi = monthly_emi(principal, rate, tenure)
        amortized_fees = fees / max(1, tenure)
        effective_monthly_cost = emi + amortized_fees
        afford_ratio = effective_monthly_cost / max(1, income)
        
        # Financial improvement scoring
        improvement_score = calculate_improvement_score(r, score, mts_score, income, effective_monthly_cost, tenure)
        
        rows.append({
            "loan_id": r.get('loan_id'),
            "lender": r.get('lender'),
            "loan_type": r.get('loan_type') or r.get('product'),
            "principal": principal,
            "rate": rate,
            "tenure": tenure,
            "fees": fees,
            "emi": round(emi, 2),
            "effective_monthly_cost": round(effective_monthly_cost, 2),
            "afford_ratio": round(afford_ratio, 3),
            "min_score": int(r.get('min_score') or 0),
            "improvement_score": improvement_score
        })

    cand_df = pd.DataFrame(rows)
    
    # Enhanced scoring that balances cost with financial improvement
    cand_df['score_rank'] = cand_df.apply(
        lambda r: calculate_overall_score(r, income, score, mts_score),
        axis=1
    )
    cand_df = cand_df.sort_values('score_rank')
    best = cand_df.iloc[0].to_dict()
    
    reasons = generate_recommendation_reasons(best, income, score, mts_score)
    
    return {"found": True, "best": best, "reason_list": reasons, "need_estimate": need, "candidates": cand_df.to_dict(orient='records')}

def calculate_improvement_score(loan_row, credit_score, mts_score, monthly_income, monthly_cost, tenure):
    """
    Calculate how much this loan can improve user's financial health.
    """
    loan_type = loan_row.get('loan_type', '') or loan_row.get('product', '')
    rate = float(loan_row.get('annual_rate') or 0)
    lender = loan_row.get('lender', '')
    
    score = 0
    
    # Loan type scoring (education, home loans improve credit more than personal loans)
    if 'education' in str(loan_type).lower():
        score += 30  # Education loans build long-term value
    elif 'home' in str(loan_type).lower():
        score += 25  # Home loans are secured and improve credit significantly
    elif 'business' in str(loan_type).lower():
        score += 20  # Business loans can improve income potential
    elif 'gold' in str(loan_type).lower():
        score += 10  # Secured loans are better than unsecured
    elif 'vehicle' in str(loan_type).lower():
        score += 15  # Asset-building loans
    elif 'micro' in str(loan_type).lower():
        score += 5   # Small credit building
    else:
        score += 8   # Generic personal loans
    
    # Interest rate scoring (lower is better for financial health)
    if rate < 10:
        score += 20
    elif rate < 15:
        score += 15
    elif rate < 20:
        score += 10
    else:
        score += 5
    
    # Lender type scoring (banks > NBFCs > microfinance > local vendors)
    if 'bank' in str(lender).lower():
        score += 15
    elif any(n in str(lender).lower() for n in ['finance', 'capital', 'limited', 'ltd']):
        score += 10
    elif any(m in str(lender).lower() for m in ['gram', 'mandal', 'gat', 'sewa', 'micro']):
        score += 8
    else:
        score += 5  # Local vendors
    
    # Tenure scoring (longer tenures for productive loans are better)
    if 'education' in str(loan_type).lower() and tenure >= 60:
        score += 10
    elif 'home' in str(loan_type).lower() and tenure >= 120:
        score += 10
    elif 'business' in str(loan_type).lower() and tenure >= 24:
        score += 8
    
    return score

def calculate_overall_score(loan_candidate, monthly_income, credit_score, mts_score):
    """
    Calculate overall score balancing cost with financial improvement.
    """
    cost_component = loan_candidate['effective_monthly_cost']
    afford_ratio = loan_candidate['afford_ratio']
    improvement_score = loan_candidate['improvement_score']
    rate = loan_candidate['rate']
    
    # Penalty for high cost relative to income
    affordability_penalty = 0
    if afford_ratio > 0.4:
        affordability_penalty = 1000  # High penalty for unaffordable loans
    elif afford_ratio > 0.3:
        affordability_penalty = 500
    elif afford_ratio > 0.25:
        affordability_penalty = 200
    
    # Penalty for very high interest rates
    rate_penalty = 0
    if rate > 25:
        rate_penalty = 500
    elif rate > 20:
        rate_penalty = 200
    elif rate > 18:
        rate_penalty = 100
    
    # Weight the components: cost (60%), improvement potential (40%)
    # Lower score_rank is better
    score_rank = (cost_component * 0.6) - (improvement_score * 10) + affordability_penalty + rate_penalty
    
    return score_rank

def generate_recommendation_reasons(best_loan, monthly_income, credit_score, mts_score):
    """
    Generate human-readable reasons for loan recommendation.
    """
    reasons = []
    
    loan_type = best_loan.get('loan_type', '') or 'General Loan'
    lender = best_loan.get('lender', 'Financial Institution')
    
    # Primary reason
    reasons.append(f"Recommended {loan_type} from {lender} with {best_loan['rate']}% interest rate.")
    
    # Affordability assessment
    afford_ratio = best_loan['afford_ratio']
    if afford_ratio < 0.15:
        reasons.append("Loan is very affordable (less than 15% of monthly income).")
    elif afford_ratio < 0.25:
        reasons.append("Loan is affordable (15-25% of monthly income).")
    elif afford_ratio < 0.35:
        reasons.append("Loan is moderately affordable (25-35% of monthly income). Consider budgeting carefully.")
    else:
        reasons.append("Loan stretches your budget (over 35% of income). Verify your ability to repay.")
    
    # Financial improvement potential
    improvement_score = best_loan.get('improvement_score', 0)
    if improvement_score > 60:
        reasons.append("This loan type builds strong credit history and financial standing.")
    elif improvement_score > 40:
        reasons.append("This loan helps establish positive repayment patterns.")
    elif improvement_score > 20:
        reasons.append("This loan provides reasonable financial benefits.")
    
    # Specific benefits
    if 'education' in str(loan_type).lower():
        reasons.append("Education loans build long-term earning potential and excellent credit history.")
    elif 'home' in str(loan_type).lower():
        reasons.append("Home loans are secured and significantly boost your credit profile.")
    elif 'business' in str(loan_type).lower():
        reasons.append("Business financing can increase your income-generating capacity.")
    
    # Warning if needed
    if best_loan['min_score'] > credit_score:
        reasons.append("Note: Your current score is below typical requirements; this lender has flexible criteria.")
    
    return reasons

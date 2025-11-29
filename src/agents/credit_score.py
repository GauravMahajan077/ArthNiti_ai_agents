# src/agents/credit_score.py
import numpy as np

def compute_credit_score(tx_df, monthly_income: float):
    """
    Deterministic rule-based credit score between 300 - 850.
    Returns: {"score": int, "details": {...}}
    """
    base = 650
    txs = tx_df.copy()
    n = len(txs)
    if n == 0:
        return {"score": 350, "details": "no transactions"}

    total_debits = txs.loc[txs['amount'] < 0, 'amount'].abs().sum()
    total_credits = txs.loc[txs['amount'] > 0, 'amount'].sum() or 1.0
    utilization = min(5.0, (total_debits / total_credits))

    # activity bonus
    activity_bonus = int(min(40, (n / 40.0) * 40))

    # large tx penalty (relative to median)
    median_abs = float(txs['amount'].abs().median()) if n > 0 else 0.0
    large_tx_count = int(txs[txs['amount'].abs() >= (median_abs * 4)].shape[0]) if median_abs > 0 else 0
    shock_penalty = min(100, large_tx_count * 15)

    # pending payments penalty
    pendings = int(txs['status'].fillna('').str.lower().str.contains('pending|failed|due', na=False).sum())
    pending_penalty = min(100, pendings * 20)

    # utilization penalty
    util_pen = min(200, int(utilization * 50))

    # affordability penalty: rough monthly obligations estimated from EMI-like description
    emi_txs = txs[txs['description'].fillna('').str.lower().str.contains('emi|loan|installment|card', na=False)]
    est_monthly_debt = float(emi_txs['amount'].abs().sum())
    affordability_ratio = (est_monthly_debt / (monthly_income or 1.0))
    aff_pen = 0
    if affordability_ratio > 0.5:
        aff_pen = 120
    elif affordability_ratio > 0.3:
        aff_pen = 60

    score = base + activity_bonus - shock_penalty - pending_penalty - util_pen - aff_pen
    score = int(max(300, min(850, score)))

    details = {
        "n_tx": int(n),
        "total_debits": float(total_debits),
        "total_credits": float(total_credits),
        "utilization": float(utilization),
        "large_tx_count": large_tx_count,
        "pending_count": int(pendings),
        "estimated_monthly_debt": float(est_monthly_debt),
        "affordability_ratio": float(affordability_ratio)
    }
    return {"score": score, "details": details}

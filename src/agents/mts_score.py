# src/agents/mts_score.py
"""
MTS-score agent implementing the weighted formula:

MTS = 0.4 * BehavioralScore
    + 0.3 * CashflowStabilityScore
    + 0.2 * RepaymentSignalScore
    + 0.1 * PositiveUsageScore

Each sub-score is 0..100. Final MTS is rounded int in 0..100.

The agent:
- If users.csv row contains non-empty 'mts_score', uses that (source='provided').
- Otherwise computes using transaction data and optional user metadata (source='computed').

The heuristics are intentionally conservative and defensive (works on messy real CSVs).
"""

from typing import Dict, Any
import pandas as pd
import numpy as np

# ---------- Helpers ----------
def safe_contains(series, patterns):
    """Return boolean Series whether any of the patterns appear (case-insensitive)."""
    pats = "|".join([p for p in patterns])
    return series.fillna("").str.lower().str.contains(pats, na=False)

def months_between_dates(dts):
    """Return number of months covered by a date Series (pandas datetime)"""
    dts = dts.dropna()
    if len(dts) == 0:
        return 0
    first = dts.min()
    last = dts.max()
    if pd.isna(first) or pd.isna(last):
        return 0
    return max(1, (last.year - first.year) * 12 + (last.month - first.month) + 1)

# ---------- Subscore computations ----------
def behavioral_score(tx_df: pd.DataFrame, user_row: pd.Series) -> Dict[str, Any]:
    """
    Compute BehavioralScore (0..100) from checklist:
    - UPI success rate >95% -> +15
    - Regular UPI spending >=3/month -> +10
    - Bill payments >=80% on/before due date -> +10  (approx using status posted)
    - Auto-debit/recurring payments used -> +20 (detect 'auto' or recurring descriptions)
    - No payment bounces in last 90 days -> +20
    - Repayment reminders acknowledged -> +10 (user_row.reminder_ack or inferred)
    - Financial app usage -> +15 (user_row.fin_app_usage)
    """
    pts = 0
    details = {}

    # ensure tx_df exists
    if tx_df is None or len(tx_df) == 0:
        # no transactions -> minimal behavioral score
        details['note'] = 'no transactions'
        return {"score": 20, "details": details}

    # Normalize date & description/status
    tx = tx_df.copy()
    tx['description'] = tx.get('description', "").fillna("").astype(str)
    tx['status'] = tx.get('status', "").fillna("").astype(str)
    tx['date'] = pd.to_datetime(tx.get('date'), errors='coerce')

    # UPI transactions heuristics (description contains 'upi' or 'googlepay' or 'phonepe' or 'paytm')
    upi_mask = tx['description'].str.lower().str.contains('upi|googlepay|phonepe|paytm|bhim|gpay', na=False)
    upi_total = upi_mask.sum()
    upi_success = ((upi_mask) & (tx['status'].str.lower().str.contains('post|posted|success|done|completed', na=False))).sum()
    upi_success_rate = (upi_success / upi_total) if upi_total>0 else 0.0
    if upi_success_rate > 0.95 and upi_total>0:
        pts += 15
        details['upi_success_rate_bonus'] = True
    details['upi_total'] = int(upi_total)
    details['upi_success_rate'] = float(round(upi_success_rate,3))

    # Regular UPI spending >=3/month
    mcount = 0
    months = months_between_dates(tx.loc[upi_mask, 'date'])
    if months > 0:
        mcount = int(round(upi_total / months))
    if mcount >= 3:
        pts += 10
        details['regular_upi_per_month'] = mcount

    # Bill payments >=80% on/before due date -> approximate: bill txs with status posted/paid
    bill_mask = tx['description'].str.lower().str.contains('bill|utility|electricity|water|gas|telephone|internet', na=False)
    bill_total = bill_mask.sum()
    bill_paid = ((bill_mask) & (tx['status'].str.lower().str.contains('post|posted|paid|success', na=False))).sum()
    bill_ratio = (bill_paid / bill_total) if bill_total>0 else 0.0
    details['bill_total'] = int(bill_total)
    details['bill_paid'] = int(bill_paid)
    details['bill_paid_ratio'] = float(round(bill_ratio,3))
    if bill_total>0 and bill_ratio >= 0.8:
        pts += 10

    # Auto-debit/recurring payments used -> look for 'auto' 'standing' 'recurr' or repeating descriptions
    auto_mask = tx['description'].str.lower().str.contains('auto-debit|auto debit|auto|standing|recurr|recurring|monthly', na=False)
    auto_present = auto_mask.sum() > 0
    # also detect recurring by same description appearing at least 2-3 times
    recurring = tx['description'].value_counts()
    recurring_present = ((recurring >= 3).sum() > 0)
    if auto_present or recurring_present:
        pts += 20
        details['auto_present'] = bool(auto_present)
        details['recurring_present'] = bool(recurring_present)

    # No payment bounces in last 90 days -> check status contains 'bounce' or 'failed' recently
    recent_cutoff = pd.Timestamp.now() - pd.Timedelta(days=90)
    recent_mask = tx['date'].notna() & (tx['date'] >= recent_cutoff)
    bounce_recent = tx.loc[recent_mask, 'status'].str.lower().str.contains('bounce|failed|nsf|insufficient', na=False).sum()
    if bounce_recent == 0:
        pts += 20
    details['bounce_recent'] = int(bounce_recent)

    # Repayment reminders acknowledged -> if user_row.reminder_ack present or txn with 'ack' pattern
    rem_ack = False
    try:
        if user_row is not None and 'reminder_ack' in user_row.index and str(user_row.get('reminder_ack')).strip() != "":
            # Accept true-ish values like '1','true','yes'
            val = str(user_row.get('reminder_ack')).strip().lower()
            if val in ('1','true','yes','y','ack','acknowledged'):
                rem_ack = True
    except Exception:
        rem_ack = False
    # fallback: detect transactions with 'ack' or 'reminder' in description
    ack_tx = tx['description'].str.lower().str.contains('ack|acknowledge|reminder|responded', na=False).sum()
    if rem_ack or ack_tx>0:
        pts += 10
        details['reminder_ack'] = True

    # Financial app usage -> optional field 'fin_app_usage' in user_row (true-ish)
    fin_app = False
    try:
        if user_row is not None and 'fin_app_usage' in user_row.index and str(user_row.get('fin_app_usage')).strip()!="":
            val = str(user_row.get('fin_app_usage')).strip().lower()
            if val in ('1','true','yes','y'):
                fin_app = True
    except Exception:
        fin_app = False
    if fin_app:
        pts += 15
        details['fin_app_usage'] = True

    # Cap to 100
    pts = max(0, min(100, pts))
    return {"score": int(round(pts)), "details": details}

def cashflow_stability_score(tx_df: pd.DataFrame, user_row: pd.Series) -> Dict[str, Any]:
    """
    Cashflow Stability (0..100) components:
    - Net Monthly Surplus > 1000 -> +15
    - Salary/regular credits consistent (>=2/month) -> +20
    - Balance variance <25% (last 60-90 days) -> +20
    - No overdrafts/zero balance alerts -> +15
    - Expense-to-income ratio <60% -> +10
    """
    pts = 0
    details = {}
    if tx_df is None or len(tx_df) == 0:
        details['note'] = 'no transactions'
        return {"score": 25, "details": details}

    tx = tx_df.copy()
    tx['date'] = pd.to_datetime(tx.get('date'), errors='coerce')
    tx['amount'] = tx.get('amount', 0).astype(float)

    # compute monthly net (credits - debits)
    monthly = tx.set_index('date').resample('M')['amount'].sum()
    if len(monthly) == 0:
        details['note'] = 'no monthly buckets'
        return {"score": 30, "details": details}
    avg_monthly_net = float(monthly.mean())
    details['avg_monthly_net'] = round(avg_monthly_net,2)
    if avg_monthly_net > 1000:
        pts += 15

    # Salary/regular credits consistent (>=2/month, similar amount)
    credit_tx = tx[tx['amount'] > 0].copy()
    salary_mask = credit_tx['description'].str.lower().str.contains('salary|payroll|ctc|salary credit', na=False)
    salary_months = months_between_dates(credit_tx.loc[salary_mask, 'date'])
    # Approx check: at least 2 salary credits overall and months covered >=2
    if salary_mask.sum() >= 2 and salary_months >= 2:
        pts += 20
        details['salary_credits'] = int(salary_mask.sum())

    # Balance variance <25% last 60-90 days: approximate using monthly totals variance
    if len(monthly) >= 3:
        window = monthly.tail(3)  # last ~3 months
        mean = window.mean()
        std = window.std()
        var_pct = (std / (abs(mean) if abs(mean)>0 else 1.0)) * 100.0
        details['balance_variance_pct'] = float(round(var_pct,2))
        if var_pct < 25.0:
            pts += 20

    # No overdrafts/zero balance alerts -> detect descriptions containing 'overdraft' or 'zero balance'
    overdraft_hits = tx['description'].str.lower().str.contains('overdraft|zero balance|zero_balance|insufficient', na=False).sum()
    if overdraft_hits == 0:
        pts += 15
    details['overdraft_hits'] = int(overdraft_hits)

    # Expense-to-income ratio <60% -> compute total debits / monthly_income
    monthly_income = float(user_row.get('monthly_income') or 0) if user_row is not None else 0.0
    avg_monthly_expense = -1.0 * tx[tx['amount'] < 0].set_index('date').resample('M')['amount'].sum().mean() if len(tx)>0 else 0.0
    details['avg_monthly_expense'] = float(round(avg_monthly_expense,2)) if not np.isnan(avg_monthly_expense) else 0.0
    if monthly_income > 0:
        ratio = (avg_monthly_expense / monthly_income)
        details['expense_income_ratio'] = float(round(ratio,3)) if not np.isnan(ratio) else 0.0
        if ratio < 0.6:
            pts += 10

    pts = max(0, min(100, pts))
    return {"score": int(round(pts)), "details": details}

def repayment_signal_score(tx_df: pd.DataFrame, user_row: pd.Series) -> Dict[str, Any]:
    """
    Repayment signals (0..100):
    - EMI payments on/before due date -> +30 (approx: posted EMI txs)
    - Utility bill payment streak >=3 months -> +30
    - Past bounce flag -> -10 penalty
    - Responds to repayment reminders -> +10
    """
    pts = 0
    details = {}
    if tx_df is None or len(tx_df) == 0:
        return {"score": 25, "details": {"note": "no transactions"}}

    tx = tx_df.copy()
    tx['date'] = pd.to_datetime(tx.get('date'), errors='coerce')
    tx['description'] = tx.get('description', "").fillna("").astype(str)
    tx['status'] = tx.get('status', "").fillna("").astype(str)

    # EMI on-time: detect 'emi' and status posted/paid
    emi_mask = tx['description'].str.lower().str.contains('emi|installment|loan', na=False)
    emi_posted = ((emi_mask) & (tx['status'].str.lower().str.contains('post|posted|paid|success', na=False))).sum()
    emi_total = emi_mask.sum()
    details['emi_total'] = int(emi_total)
    details['emi_posted'] = int(emi_posted)
    if emi_total > 0 and emi_posted / emi_total >= 0.9:
        pts += 30
    elif emi_total > 0 and emi_posted > 0:
        pts += 15

    # Utility bill payment streak >=3 months: detect bill txs per month
    bill_mask = tx['description'].str.lower().str.contains('bill|utility|electricity|water|gas|telephone|internet', na=False)
    if bill_mask.sum() > 0:
        bills = tx.loc[bill_mask].set_index('date').resample('M').size()
        # count consecutive months with bills (approx using last months)
        streak = 0
        # check last 6 months
        last_months = bills.tail(6)
        for v in last_months[::-1]:
            if v > 0:
                streak += 1
            else:
                break
        details['bill_streak_months'] = int(streak)
        if streak >= 3:
            pts += 30
        elif streak >= 1:
            pts += 10

    # Past bounce flag - penalize
    bounce_any = tx['status'].str.lower().str.contains('bounce|failed|nsf|insufficient', na=False).sum()
    if bounce_any > 0:
        pts -= 10
    details['bounce_any'] = int(bounce_any)

    # Responds to repayment reminders -> user_row.reminder_ack or txn ack detection
    rem_ack = False
    if user_row is not None and 'reminder_ack' in user_row.index and str(user_row.get('reminder_ack')).strip()!="":
        v = str(user_row.get('reminder_ack')).strip().lower()
        if v in ('1','true','yes','y','ack','acknowledged'):
            rem_ack = True
    ack_tx = tx['description'].str.lower().str.contains('ack|acknowledge|responded|reminder', na=False).sum()
    if rem_ack or ack_tx > 0:
        pts += 10
        details['reminder_ack'] = True

    pts = max(0, min(100, pts))
    return {"score": int(round(pts)), "details": details}

def positive_usage_score(tx_df: pd.DataFrame, user_row: pd.Series) -> Dict[str, Any]:
    """
    Positive usage (0..100):
    - Prepaid recharge >=1/month -> +5
    - Savings transfers to other accounts -> +10 (detect 'transfer' credits)
    - Minimum balance >=1000 maintained -> +10 (approx using monthly minima)
    - Long-term UPI activity (>6 months) -> +5
    """
    pts = 0
    details = {}
    if tx_df is None or len(tx_df) == 0:
        return {"score": 20, "details": {"note": "no transactions"}}

    tx = tx_df.copy()
    tx['date'] = pd.to_datetime(tx.get('date'), errors='coerce')
    tx['description'] = tx.get('description', "").fillna("").astype(str)
    tx['amount'] = tx.get('amount', 0).astype(float)

    months = months_between_dates(tx['date'])
    # Prepaid recharge detection
    recharge_mask = tx['description'].str.lower().str.contains('recharge|topup|mobile recharge|prepaid', na=False)
    recharge_total = recharge_mask.sum()
    if months > 0 and (recharge_total / months) >= 1:
        pts += 5
    details['recharge_per_month'] = round((recharge_total / months) if months>0 else 0,2)

    # Savings transfers -> detect credits with 'transfer' or 'savings'
    transfer_mask = tx['description'].str.lower().str.contains('transfer|savings|savings transfer', na=False)
    transfer_total = ((transfer_mask) & (tx['amount'] > 0)).sum()
    if transfer_total > 0:
        pts += 10
    details['savings_transfers'] = int(transfer_total)

    # Minimum balance >=1000 maintained -> approximate using monthly net minima
    monthly_net = tx.set_index('date').resample('M')['amount'].sum()
    if len(monthly_net) > 0:
        min_month = monthly_net.min()
        details['min_monthly_net'] = float(min_month)
        if min_month >= 1000:
            pts += 10

    # Long-term UPI activity > 6 months
    upi_mask = tx['description'].str.lower().str.contains('upi|googlepay|phonepe|paytm|gpay|bhim', na=False)
    if upi_mask.sum() > 0:
        span_months = months_between_dates(tx.loc[upi_mask, 'date'])
        details['upi_span_months'] = int(span_months)
        if span_months >= 6:
            pts += 5

    pts = max(0, min(100, pts))
    return {"score": int(round(pts)), "details": details}

# ---------- Public API ----------
def compute_mts_from_data(tx_df: pd.DataFrame, user_row: pd.Series = None) -> Dict[str, Any]:
    """Compute all 4 subscores and combine using weights to produce final MTS (0..100)."""
    b = behavioral_score(tx_df, user_row)
    c = cashflow_stability_score(tx_df, user_row)
    r = repayment_signal_score(tx_df, user_row)
    p = positive_usage_score(tx_df, user_row)

    # weights
    w_b, w_c, w_r, w_p = 0.4, 0.3, 0.2, 0.1

    # combine (weighted average)
    mts_value = (w_b * b['score']) + (w_c * c['score']) + (w_r * r['score']) + (w_p * p['score'])
    mts_value = int(round(max(0, min(100, mts_value))))

    details = {
        "behavioral": b,
        "cashflow": c,
        "repayment": r,
        "positive_usage": p,
        "weights": {"behavioral": w_b, "cashflow": w_c, "repayment": w_r, "positive_usage": w_p},
        "raw_weighted": mts_value
    }
    return {"value": mts_value, "source": "computed", "mts_details": details}

def get_mts_score(user_row: pd.Series, tx_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Public entrypoint: if user_row contains 'mts_score' (non-empty), use it.
    Otherwise compute from data.
    Returns dict: {'value': int, 'source': 'provided'|'computed', 'mts_details': {...}}
    """
    # Prefer provided mts_score if present and numeric
    if user_row is not None and 'mts_score' in user_row.index:
        raw = user_row.get('mts_score')
        if raw is not None and str(raw).strip() != "":
            try:
                val = int(round(float(raw)))
                val = max(0, min(100, val))
                return {"value": val, "source": "provided", "mts_details": {"note": "value taken from users.csv"}}
            except Exception:
                # fallthrough to compute
                pass

    # Compute from data
    return compute_mts_from_data(tx_df, user_row)

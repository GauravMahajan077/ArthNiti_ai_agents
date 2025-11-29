# src/agents/notifier.py
import uuid
import time
import pandas as pd
from src.db import save_notification

def create_reminders_for_user(user_id: str, tx_df: pd.DataFrame, loans_df, score: int):
    """
    Generate reminders (pending tx, EMIs, risk actions). Persist via save_notification.
    """
    reminders = []
    now_ts = int(time.time())

    # 1) pending transactions
    pending_mask = tx_df['status'].fillna('').str.lower().str.contains('pending|due|failed', na=False)
    pendings = tx_df[pending_mask]
    for _, r in pendings.iterrows():
        when_ts = now_ts + 24 * 3600
        message = f"Pending transaction: {r.get('description','')} amount {r.get('amount')}. Please verify."
        rec = {"id": str(uuid.uuid4()), "user_id": user_id, "kind": "pending_tx", "when_ts": when_ts, "message": message, "created_at": now_ts}
        save_notification(rec)
        reminders.append(rec)

    # 2) upcoming EMIs (heuristic: tx descriptions containing 'emi', etc.)
    emi_mask = tx_df['description'].fillna('').str.lower().str.contains('emi|installment|loan|card', na=False)
    emis = tx_df[emi_mask]
    for _, r in emis.iterrows():
        when_ts = now_ts + 7 * 24 * 3600
        message = f"Upcoming EMI/payment: {r.get('description','')} amount {r.get('amount')}. Ensure funds."
        rec = {"id": str(uuid.uuid4()), "user_id": user_id, "kind": "emi", "when_ts": when_ts, "message": message, "created_at": now_ts}
        save_notification(rec)
        reminders.append(rec)

    # 3) risk action reminders for medium/high risk
    if score < 700:
        when_ts = now_ts + 2 * 24 * 3600
        message = "Risk mitigation: follow credit improvement steps and enable auto-pay / reminders."
        rec = {"id": str(uuid.uuid4()), "user_id": user_id, "kind": "risk_action", "when_ts": when_ts, "message": message, "created_at": now_ts}
        save_notification(rec)
        reminders.append(rec)

    # 4) default monthly check
    if not reminders:
        when_ts = now_ts + 30 * 24 * 3600
        message = "Monthly financial check: review transactions and budget."
        rec = {"id": str(uuid.uuid4()), "user_id": user_id, "kind": "monthly_check", "when_ts": when_ts, "message": message, "created_at": now_ts}
        save_notification(rec)
        reminders.append(rec)

    return reminders

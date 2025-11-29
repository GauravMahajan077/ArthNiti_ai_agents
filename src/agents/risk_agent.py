# src/agents/risk_agent.py
def assess_risk(score: int, tx_df):
    """
    Returns {'risk_level': 'LOW'|'MEDIUM'|'HIGH', 'notes': str}
    """
    notes = []
    if score < 550:
        risk = "HIGH"
        notes.append("Low credit score.")
    elif score < 700:
        risk = "MEDIUM"
        notes.append("Moderate credit score.")
    else:
        risk = "LOW"
        notes.append("Score in good range.")

    # large debit spikes escalate risk
    if len(tx_df) > 0:
        # Check if 'amount' column exists
        if 'amount' in tx_df.columns:
            median_abs = float(tx_df['amount'].abs().median())
            big_spikes = int(tx_df[tx_df['amount'].abs() >= (median_abs * 4)].shape[0]) if median_abs > 0 else 0
            if big_spikes >= 2:
                notes.append(f"{big_spikes} large transactions detected.")
                if risk == "LOW":
                    risk = "MEDIUM"
                elif risk == "MEDIUM":
                    risk = "HIGH"

    # pending transactions
    pend = 0
    if len(tx_df) > 0 and 'status' in tx_df.columns:
        pend = int(tx_df['status'].fillna('').str.lower().str.contains('pending|due|failed', na=False).sum())
    if pend > 0:
        notes.append(f"{pend} pending/failed transactions.")

    return {"risk_level": risk, "notes": " ".join(notes)}

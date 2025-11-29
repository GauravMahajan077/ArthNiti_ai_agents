# src/utils_finance.py
def monthly_emi(principal: float, annual_rate_pct: float, months: int) -> float:
    """
    Compute EMI (monthly payment) given principal, annual percent rate and months.
    """
    if months <= 0:
        return float('inf')
    r = (annual_rate_pct or 0.0) / 100.0 / 12.0
    if r == 0:
        return principal / months
    emi = principal * r * (1 + r)**months / ((1 + r)**months - 1)
    return emi

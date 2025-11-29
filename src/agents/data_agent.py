# src/agents/data_agent.py
"""
Data Agent responsible for collecting and orchestrating all user-specific 
financial data from various agents and generating a consolidated report.
"""

import pandas as pd
from typing import Dict, Any
from src.agents.mts_score import get_mts_score
from src.agents.credit_score import compute_credit_score
from src.agents.risk_agent import assess_risk
from src.agents.loan_agent import pick_best_loan
from src.agents.notifier import create_reminders_for_user

class DataAgent:
    def __init__(self):
        self.user_data = {}
        self.agents_data = {}
    
    def collect_user_data(self, user_id: str, users_df: pd.DataFrame, 
                         transactions_df: pd.DataFrame, loans_df: pd.DataFrame) -> Dict[str, Any]:
        """
        Collect all relevant data for a specific user.
        
        Args:
            user_id: The ID of the user
            users_df: DataFrame containing all users data
            transactions_df: DataFrame containing all transactions data
            loans_df: DataFrame containing all loans data
            
        Returns:
            Dictionary containing all user data and agent results
        """
        # Find user data
        user_row = users_df[users_df['user_id'] == user_id]
        if user_row.empty:
            # Try to find by user_number
            user_row = users_df[users_df['user_number'] == user_id[1:] if user_id.startswith('u') else user_id]
            
        if user_row.empty:
            raise ValueError(f"User {user_id} not found")
            
        user_row = user_row.iloc[0]
        
        # Filter transactions for this user
        user_transactions = transactions_df[transactions_df['user_id'] == user_row['user_id']].copy()
        
        # Store basic user information and transactions
        self.user_data = {
            "user_id": user_row['user_id'],
            "user_number": user_row.get('user_number', ''),
            "full_name": user_row.get('full_name', ''),
            "email": user_row.get('email', ''),
            "phone": user_row.get('phone', ''),
            "monthly_income": float(user_row.get('monthly_income', 0) or 0),
            "aadhaar_number": user_row.get('aadhaar_number', ''),
            "pan_number": user_row.get('pan_number', ''),
        }
        
        # Store user transactions for use by other methods
        self.user_transactions = user_transactions
        
        # Collect data from all agents
        self._collect_mts_data(user_row, user_transactions)
        self._collect_credit_score_data(user_transactions)
        self._collect_risk_data(user_transactions)  # Pass transactions
        self._collect_loan_data(loans_df, user_transactions)
        self._collect_reminders_data(user_transactions, loans_df)
        
        # Generate consolidated report
        consolidated_report = self._generate_consolidated_report()
        
        return consolidated_report
    
    def _collect_mts_data(self, user_row: pd.Series, user_transactions: pd.DataFrame):
        """Collect MTS score data."""
        try:
            mts_result = get_mts_score(user_row, user_transactions)
            self.agents_data['mts'] = mts_result
        except Exception as e:
            self.agents_data['mts'] = {"error": str(e)}
    
    def _collect_credit_score_data(self, user_transactions: pd.DataFrame):
        """Collect credit score data."""
        try:
            credit_score_result = compute_credit_score(
                user_transactions, 
                self.user_data['monthly_income']
            )
            self.agents_data['credit_score'] = credit_score_result
        except Exception as e:
            self.agents_data['credit_score'] = {"error": str(e)}
    
    def _collect_risk_data(self, user_transactions: pd.DataFrame):
        """Collect risk assessment data."""
        try:
            # Need credit score for risk assessment
            credit_score = self.agents_data.get('credit_score', {}).get('score', 500)
            
            risk_result = assess_risk(credit_score, user_transactions)
            self.agents_data['risk'] = risk_result
        except Exception as e:
            self.agents_data['risk'] = {"error": str(e)}
    
    def _collect_loan_data(self, loans_df: pd.DataFrame, user_transactions: pd.DataFrame):
        """Collect loan recommendation data."""
        try:
            # Prepare user profile for loan agent
            credit_score = self.agents_data.get('credit_score', {}).get('score', 500)
            mts_score = self.agents_data.get('mts', {}).get('value', 50)
            
            user_profile = {
                "score": credit_score,
                "monthly_income": self.user_data['monthly_income'],
                "txs_df": user_transactions,
                "mts_score": mts_score
            }
            
            loan_result = pick_best_loan(user_profile, loans_df)
            self.agents_data['loan'] = loan_result
        except Exception as e:
            self.agents_data['loan'] = {"error": str(e)}
    
    def _collect_reminders_data(self, user_transactions: pd.DataFrame, loans_df: pd.DataFrame):
        """Collect financial reminders data."""
        try:
            credit_score = self.agents_data.get('credit_score', {}).get('score', 500)
            reminders = create_reminders_for_user(
                self.user_data['user_id'], 
                user_transactions, 
                loans_df, 
                credit_score
            )
            self.agents_data['reminders'] = reminders
        except Exception as e:
            self.agents_data['reminders'] = {"error": str(e)}
    
    def _generate_consolidated_report(self) -> Dict[str, Any]:
        """Generate a consolidated report from all collected data."""
        report = {
            "user_info": self.user_data,
            "financial_health": {
                "mts_score": self.agents_data.get('mts', {}),
                "credit_score": self.agents_data.get('credit_score', {}),
                "risk_assessment": self.agents_data.get('risk', {}),
            },
            "recommendations": {
                "loan": self.agents_data.get('loan', {}),
                "reminders": self.agents_data.get('reminders', []),
            },
            "metadata": {
                "generated_at": pd.Timestamp.now().isoformat(),
                "version": "1.0"
            }
        }
        
        return report

# Convenience function for backward compatibility
def collect_user_financial_data(user_id: str, users_df: pd.DataFrame, 
                               transactions_df: pd.DataFrame, loans_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Convenience function to collect all user financial data.
    
    Args:
        user_id: The ID of the user
        users_df: DataFrame containing all users data
        transactions_df: DataFrame containing all transactions data
        loans_df: DataFrame containing all loans data
        
    Returns:
        Dictionary containing consolidated user financial report
    """
    agent = DataAgent()
    return agent.collect_user_data(user_id, users_df, transactions_df, loans_df)
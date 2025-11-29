# src/agents/smart_coach.py
"""
Smart Coach Agent that interprets the consolidated financial report 
and provides personalized financial advice and recommendations.
"""

import pandas as pd
from typing import Dict, Any, List
from src.agents.data_agent import DataAgent

class SmartCoach:
    def __init__(self):
        self.coaching_context = {}
    
    def process_user_data(self, user_financial_report: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process the consolidated user financial report and generate personalized coaching.
        
        Args:
            user_financial_report: The consolidated report from DataAgent
            
        Returns:
            Dictionary containing personalized financial coaching and recommendations
        """
        self.coaching_context = user_financial_report
        
        # Extract key metrics
        user_info = user_financial_report.get("user_info", {})
        financial_health = user_financial_report.get("financial_health", {})
        recommendations = user_financial_report.get("recommendations", {})
        
        # Generate personalized insights
        insights = self._generate_financial_insights(financial_health)
        
        # Generate recommendations
        coaching_recommendations = self._generate_coaching_recommendations(
            financial_health, recommendations
        )
        
        # Generate action plan
        action_plan = self._generate_action_plan(financial_health, recommendations)
        
        # Generate coaching response
        coaching_response = {
            "user_summary": {
                "name": user_info.get("full_name", "User"),
                "monthly_income": user_info.get("monthly_income", 0),
            },
            "insights": insights,
            "recommendations": coaching_recommendations,
            "action_plan": action_plan,
            "overall_score": self._calculate_overall_score(financial_health),
            "metadata": {
                "processed_at": pd.Timestamp.now().isoformat(),
                "coach_version": "1.0"
            }
        }
        
        return coaching_response
    
    def _generate_financial_insights(self, financial_health: Dict[str, Any]) -> List[str]:
        """Generate personalized financial insights based on user's financial health."""
        insights = []
        
        # MTS Score Insights
        mts_data = financial_health.get("mts_score", {})
        mts_value = mts_data.get("value", 0)
        if mts_value > 80:
            insights.append("Your financial behavior is excellent! You consistently demonstrate responsible financial habits.")
        elif mts_value > 60:
            insights.append("You have good financial habits, but there's room for improvement in some areas.")
        elif mts_value > 40:
            insights.append("Your financial behavior is average. Focus on building more consistent patterns.")
        else:
            insights.append("You need to work on establishing better financial habits and consistency.")
        
        # Credit Score Insights
        credit_data = financial_health.get("credit_score", {})
        credit_score = credit_data.get("score", 0)
        if credit_score > 750:
            insights.append("Your credit score is excellent, which gives you access to the best financial products.")
        elif credit_score > 650:
            insights.append("Your credit score is good, but improving it further can unlock better interest rates.")
        elif credit_score > 550:
            insights.append("Your credit score needs improvement to qualify for better loan terms.")
        else:
            insights.append("Your credit score is low, which may limit your access to credit. Focus on improving it.")
        
        # Risk Assessment Insights
        risk_data = financial_health.get("risk_assessment", {})
        risk_level = risk_data.get("risk_level", "UNKNOWN")
        if risk_level == "LOW":
            insights.append("Your financial risk profile is low, indicating stable financial behavior.")
        elif risk_level == "MEDIUM":
            insights.append("Your financial risk profile is moderate. Monitor your expenses and debt levels.")
        else:
            insights.append("Your financial risk profile is high. Take immediate steps to reduce debt and improve savings.")
        
        return insights
    
    def _generate_coaching_recommendations(self, financial_health: Dict[str, Any], 
                                         recommendations: Dict[str, Any]) -> List[str]:
        """Generate personalized coaching recommendations."""
        coaching_recs = []
        
        # MTS-based recommendations
        mts_data = financial_health.get("mts_score", {})
        mts_value = mts_data.get("value", 0)
        mts_details = mts_data.get("mts_details", {})
        
        if mts_value < 50:
            coaching_recs.append("Establish regular savings habits by setting aside a fixed amount each month.")
            coaching_recs.append("Create a budget to track your income and expenses more effectively.")
            coaching_recs.append("Set up automatic payments for bills to avoid late fees and improve your payment history.")
        
        # Credit score recommendations
        credit_data = financial_health.get("credit_score", {})
        credit_score = credit_data.get("score", 0)
        credit_details = credit_data.get("details", {})
        
        if credit_score < 600:
            coaching_recs.append("Focus on paying down existing debts to improve your credit utilization ratio.")
            coaching_recs.append("Make all payments on time, as payment history significantly impacts your credit score.")
            coaching_recs.append("Avoid applying for new credit frequently, as this can negatively impact your score.")
        
        # Loan recommendations
        loan_data = recommendations.get("loan", {})
        if loan_data.get("found", False):
            best_loan = loan_data.get("best", {})
            loan_type = best_loan.get("loan_type", "loan")
            coaching_recs.append(f"Consider applying for the recommended {loan_type} to address your financial needs.")
        
        # General recommendations based on financial health
        if mts_value > 70 and credit_score > 700:
            coaching_recs.append("Congratulations on your strong financial position! Consider investment opportunities to grow your wealth.")
        
        return coaching_recs
    
    def _generate_action_plan(self, financial_health: Dict[str, Any], 
                            recommendations: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate a prioritized action plan for the user."""
        action_plan = []
        
        # Immediate actions (high priority)
        action_plan.extend(self._generate_immediate_actions(financial_health))
        
        # Short-term goals (medium priority)
        action_plan.extend(self._generate_short_term_goals(financial_health))
        
        # Long-term goals (low priority)
        action_plan.extend(self._generate_long_term_goals(financial_health, recommendations))
        
        return action_plan
    
    def _generate_immediate_actions(self, financial_health: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate immediate action items."""
        actions = []
        
        # Check for pending transactions
        credit_data = financial_health.get("credit_score", {})
        credit_details = credit_data.get("details", {})
        pending_count = credit_details.get("pending_count", 0)
        
        if pending_count > 0:
            actions.append({
                "priority": "high",
                "category": "debt_management",
                "action": f"Resolve {pending_count} pending transactions immediately",
                "description": "Pending transactions can affect your credit score and financial stability.",
                "timeframe": "immediate"
            })
        
        # Check for high credit utilization
        utilization = credit_details.get("utilization", 0)
        if utilization > 0.3:
            actions.append({
                "priority": "high",
                "category": "credit_health",
                "action": "Reduce credit card utilization below 30%",
                "description": "High credit utilization negatively impacts your credit score.",
                "timeframe": "this_month"
            })
        
        return actions
    
    def _generate_short_term_goals(self, financial_health: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate short-term financial goals."""
        goals = []
        
        mts_data = financial_health.get("mts_score", {})
        mts_value = mts_data.get("value", 0)
        
        if mts_value < 60:
            goals.append({
                "priority": "medium",
                "category": "budgeting",
                "action": "Create and stick to a monthly budget",
                "description": "Track your income and expenses to gain better control over your finances.",
                "timeframe": "next_30_days"
            })
            
            goals.append({
                "priority": "medium",
                "category": "savings",
                "action": "Build an emergency fund covering 3-6 months of expenses",
                "description": "An emergency fund provides financial security during unexpected situations.",
                "timeframe": "next_6_months"
            })
        
        return goals
    
    def _generate_long_term_goals(self, financial_health: Dict[str, Any], 
                                recommendations: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate long-term financial goals."""
        goals = []
        
        # Investment goal for users with good financial health
        mts_value = financial_health.get("mts_score", {}).get("value", 0)
        credit_score = financial_health.get("credit_score", {}).get("score", 0)
        
        if mts_value > 70 and credit_score > 700:
            goals.append({
                "priority": "low",
                "category": "wealth_building",
                "action": "Start investing in diversified portfolios",
                "description": "With your strong financial foundation, consider investments to grow your wealth over time.",
                "timeframe": "next_12_months"
            })
        
        # Loan recommendation goal
        loan_data = recommendations.get("loan", {})
        if loan_data.get("found", False):
            best_loan = loan_data.get("best", {})
            loan_type = best_loan.get("loan_type", "loan")
            goals.append({
                "priority": "low",
                "category": "financial_opportunity",
                "action": f"Evaluate the recommended {loan_type}",
                "description": f"Consider this {loan_type} opportunity to meet your financial objectives.",
                "timeframe": "next_3_months"
            })
        
        return goals
    
    def _calculate_overall_score(self, financial_health: Dict[str, Any]) -> int:
        """Calculate an overall financial wellness score."""
        # Weighted average of key metrics
        mts_score = financial_health.get("mts_score", {}).get("value", 0)
        credit_score = financial_health.get("credit_score", {}).get("score", 0)
        # Normalize credit score to 0-100 scale
        normalized_credit_score = (credit_score - 300) / 5.5  # 300-850 -> 0-100
        
        # Risk factor (inverse - lower risk = higher score)
        risk_level = financial_health.get("risk_assessment", {}).get("risk_level", "HIGH")
        risk_score = {"LOW": 100, "MEDIUM": 70, "HIGH": 40}.get(risk_level, 40)
        
        # Weighted calculation
        overall_score = (
            (mts_score * 0.4) + 
            (normalized_credit_score * 0.4) + 
            (risk_score * 0.2)
        )
        
        return int(round(overall_score))

# Convenience function for easy usage
def generate_financial_coaching(user_financial_report: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate personalized financial coaching based on user's financial report.
    
    Args:
        user_financial_report: The consolidated report from DataAgent
        
    Returns:
        Dictionary containing personalized financial coaching
    """
    coach = SmartCoach()
    return coach.process_user_data(user_financial_report)
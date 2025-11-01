"""
Utility functions for data validation, preprocessing, and formatting.
"""

from typing import Dict, Any
import re


def validate_financial_data(data: Dict[str, Any]) -> tuple[bool, str]:
    """
    Validate financial data inputs for risk prediction.
    
    Args:
        data: Dictionary with financial metrics
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    required_fields = [
        "loan_amount", "annual_income", "dti", "credit_score",
        "employment_length", "loan_term", "interest_rate"
    ]
    
    # Check required fields
    for field in required_fields:
        if field not in data:
            return False, f"Missing required field: {field}"
    
    # Validate ranges
    validations = [
        (data["loan_amount"] > 0 and data["loan_amount"] <= 100000, 
         "Loan amount must be between $1 and $100,000"),
        (data["annual_income"] > 0 and data["annual_income"] <= 1000000,
         "Annual income must be between $1 and $1,000,000"),
        (data["dti"] >= 0 and data["dti"] <= 100,
         "DTI ratio must be between 0% and 100%"),
        (data["credit_score"] >= 300 and data["credit_score"] <= 850,
         "Credit score must be between 300 and 850"),
        (data["employment_length"] >= 0 and data["employment_length"] <= 50,
         "Employment length must be between 0 and 50 years"),
        (data["loan_term"] in [36, 60],
         "Loan term must be either 36 or 60 months"),
        (data["interest_rate"] >= 0 and data["interest_rate"] <= 35,
         "Interest rate must be between 0% and 35%")
    ]
    
    for is_valid, error_msg in validations:
        if not is_valid:
            return False, error_msg
    
    return True, ""


def format_currency(amount: float) -> str:
    """Format number as currency."""
    return f"${amount:,.2f}"


def format_percentage(value: float) -> str:
    """Format number as percentage."""
    return f"{value:.2f}%"


def sanitize_input(text: str) -> str:
    """Sanitize user input to prevent XSS."""
    if not text:
        return ""
    
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    
    # Limit length
    return text[:1000]


def truncate_text(text: str, max_length: int = 200) -> str:
    """Truncate text to specified length with ellipsis."""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."

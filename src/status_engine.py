"""
Status evaluation engine module for determining final subscription status.
"""

import logging
from typing import Dict


logger = logging.getLogger(__name__)


def evaluate_status(subscription: Dict, total_usage_gb: float) -> str:
    """
    Evaluate final subscription status based on usage and current status.
    
    Business Rules:
    - If usage > 150% of usage_limit_gb → final_status = SUSPENDED
    - If previous status was SUSPENDED and usage <= limit → final_status = ACTIVE
    - CANCELLED status must never change
    
    Args:
        subscription: Subscription dictionary
        total_usage_gb: Total usage in GB for the month
        
    Returns:
        Final status string (ACTIVE, SUSPENDED, or CANCELLED)
    """
    current_status = subscription.get('status', '').upper()
    usage_limit_gb = float(subscription.get('usage_limit_gb', 0))
    
    # CANCELLED status never changes
    if current_status == 'CANCELLED':
        return 'CANCELLED'
    
    # Check if usage exceeds 150% of limit
    if usage_limit_gb > 0:
        usage_percentage = (total_usage_gb / usage_limit_gb) * 100
        if usage_percentage > 150:
            return 'SUSPENDED'
    
    # If previously SUSPENDED and usage <= limit, reactivate
    if current_status == 'SUSPENDED' and total_usage_gb <= usage_limit_gb:
        return 'ACTIVE'
    
    # Otherwise, maintain current status (ACTIVE stays ACTIVE)
    return current_status if current_status in ['ACTIVE', 'SUSPENDED'] else 'ACTIVE'

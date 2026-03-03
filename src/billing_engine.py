"""
Billing engine module for calculating charges based on usage and subscription details.
"""

import logging
from typing import Dict


logger = logging.getLogger(__name__)


def calculate_bill(subscription: Dict, total_usage_gb: float) -> Dict[str, float]:
    """
    Calculate billing details for a subscription.
    
    Business Rules:
    - If usage <= usage_limit_gb → total bill = monthly_fee
    - If usage > usage_limit_gb:
        overage_gb = usage - usage_limit_gb
        overage_charge = overage_gb * 10
        total bill = monthly_fee + overage_charge
    - If status = SUSPENDED → bill only monthly_fee (no overage)
    - If status = CANCELLED → bill = 0
    
    Args:
        subscription: Subscription dictionary
        total_usage_gb: Total usage in GB for the month
        
    Returns:
        Dictionary with 'overage_gb' and 'total_bill' keys
    """
    status = subscription.get('status', '').upper()
    monthly_fee = float(subscription.get('monthly_fee', 0))
    usage_limit_gb = float(subscription.get('usage_limit_gb', 0))
    
    # CANCELLED subscriptions have bill = 0
    if status == 'CANCELLED':
        return {
            'overage_gb': 0.0,
            'total_bill': 0.0
        }
    
    # Calculate overage
    overage_gb = max(0.0, total_usage_gb - usage_limit_gb)
    
    # SUSPENDED subscriptions only pay monthly_fee (no overage)
    if status == 'SUSPENDED':
        return {
            'overage_gb': overage_gb,
            'total_bill': monthly_fee
        }
    
    # ACTIVE subscriptions pay monthly_fee + overage charges
    if total_usage_gb <= usage_limit_gb:
        total_bill = monthly_fee
    else:
        overage_charge = overage_gb * 10
        total_bill = monthly_fee + overage_charge
    
    return {
        'overage_gb': overage_gb,
        'total_bill': total_bill
    }

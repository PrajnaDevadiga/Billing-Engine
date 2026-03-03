"""
Usage aggregation module for calculating total usage per subscription.
"""

import logging
from typing import List, Dict
from collections import defaultdict


logger = logging.getLogger(__name__)


def aggregate_usage(usage_records: List[Dict]) -> Dict[str, float]:
    """
    Aggregate total data usage per subscription.
    
    Args:
        usage_records: List of usage record dictionaries
        
    Returns:
        Dictionary mapping subscription_id to total usage in GB
    """
    usage_by_subscription = defaultdict(float)
    
    for record in usage_records:
        subscription_id = record.get('subscription_id')
        data_used = record.get('data_used_gb', 0)
        
        if subscription_id:
            usage_by_subscription[subscription_id] += data_used
    
    logger.info(f"Aggregated usage for {len(usage_by_subscription)} subscriptions")
    return dict(usage_by_subscription)


def get_usage_for_subscription(subscription_id: str, aggregated_usage: Dict[str, float]) -> float:
    """
    Get total usage for a specific subscription, defaulting to 0 if not found.
    
    Args:
        subscription_id: Subscription ID to look up
        aggregated_usage: Dictionary of aggregated usage by subscription
        
    Returns:
        Total usage in GB (0 if subscription has no usage records)
    """
    return aggregated_usage.get(subscription_id, 0.0)

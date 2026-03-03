"""
Reporter module for generating billing output files and summary reports.
"""

import csv
import json
import logging
from typing import List, Dict
from pathlib import Path


logger = logging.getLogger(__name__)


def generate_billing_output(billing_data: List[Dict], output_path: str) -> None:
    """
    Generate billing_output.csv file.
    
    Args:
        billing_data: List of billing dictionaries with required fields
        output_path: Path to output CSV file
    """
    fieldnames = [
        'subscription_id',
        'customer_id',
        'plan',
        'total_usage_gb',
        'overage_gb',
        'total_bill',
        'final_status'
    ]
    
    try:
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for record in billing_data:
                writer.writerow({
                    'subscription_id': record.get('subscription_id', ''),
                    'customer_id': record.get('customer_id', ''),
                    'plan': record.get('plan', ''),
                    'total_usage_gb': round(record.get('total_usage_gb', 0), 2),
                    'overage_gb': round(record.get('overage_gb', 0), 2),
                    'total_bill': round(record.get('total_bill', 0), 2),
                    'final_status': record.get('final_status', '')
                })
        
        logger.info(f"Generated billing output file: {output_path} with {len(billing_data)} records")
        
    except Exception as e:
        logger.error(f"Error generating billing output file: {e}")
        raise


def generate_billing_summary(billing_data: List[Dict], output_path: str) -> None:
    """
    Generate billing_summary.json file with aggregated metrics.
    
    Args:
        billing_data: List of billing dictionaries
        output_path: Path to output JSON file
    """
    total_subscriptions = len(billing_data)
    
    # Count subscriptions by status
    active_count = sum(1 for r in billing_data if r.get('final_status') == 'ACTIVE')
    suspended_count = sum(1 for r in billing_data if r.get('final_status') == 'SUSPENDED')
    cancelled_count = sum(1 for r in billing_data if r.get('final_status') == 'CANCELLED')
    
    # Calculate revenue metrics
    total_revenue = sum(r.get('total_bill', 0) for r in billing_data)
    average_bill = total_revenue / total_subscriptions if total_subscriptions > 0 else 0
    
    summary = {
        'total_subscriptions': total_subscriptions,
        'active_subscriptions': active_count,
        'suspended_subscriptions': suspended_count,
        'cancelled_subscriptions': cancelled_count,
        'total_revenue': round(total_revenue, 2),
        'average_bill': round(average_bill, 2)
    }
    
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2)
        
        logger.info(f"Generated billing summary file: {output_path}")
        logger.info(f"Summary: {summary}")
        
    except Exception as e:
        logger.error(f"Error generating billing summary file: {e}")
        raise

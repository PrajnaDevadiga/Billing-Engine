"""
Data loader module for reading subscription and usage CSV files.
"""

import csv
import logging
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path


logger = logging.getLogger(__name__)


def load_subscriptions(file_path: str) -> List[Dict]:
    """
    Load subscription data from CSV file.
    
    Args:
        file_path: Path to subscriptions.csv file
        
    Returns:
        List of subscription dictionaries
    """
    subscriptions = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row_num, row in enumerate(reader, start=2):  # Start at 2 (row 1 is header)
                try:
                    # Validate required fields
                    if not row.get('subscription_id'):
                        logger.warning(f"Row {row_num}: Missing subscription_id, skipping")
                        continue
                    
                    # Parse dates
                    start_date = None
                    end_date = None
                    
                    if row.get('start_date'):
                        try:
                            start_date = datetime.strptime(row['start_date'], '%Y-%m-%d').date()
                        except ValueError:
                            logger.warning(f"Row {row_num}: Invalid start_date '{row['start_date']}', skipping")
                            continue
                    
                    if row.get('end_date'):
                        try:
                            end_date = datetime.strptime(row['end_date'], '%Y-%m-%d').date()
                        except ValueError:
                            # Empty end_date is valid
                            pass
                    
                    # Parse numeric fields with defaults
                    monthly_fee = float(row.get('monthly_fee', 0))
                    usage_limit_gb = float(row.get('usage_limit_gb', 0))
                    
                    subscription = {
                        'subscription_id': row['subscription_id'],
                        'customer_id': row.get('customer_id', ''),
                        'plan': row.get('plan', ''),
                        'monthly_fee': monthly_fee,
                        'usage_limit_gb': usage_limit_gb,
                        'status': row.get('status', '').upper(),
                        'start_date': start_date,
                        'end_date': end_date
                    }
                    
                    subscriptions.append(subscription)
                    
                except Exception as e:
                    logger.error(f"Row {row_num}: Error processing subscription: {e}")
                    continue
                    
    except FileNotFoundError:
        logger.error(f"Subscriptions file not found: {file_path}")
        raise
    except Exception as e:
        logger.error(f"Error reading subscriptions file: {e}")
        raise
    
    logger.info(f"Loaded {len(subscriptions)} subscriptions")
    return subscriptions


def load_usage(file_path: str, target_month: int = 3, target_year: int = 2024) -> List[Dict]:
    """
    Load usage data from CSV file, filtering for specific month.
    
    Args:
        file_path: Path to usage.csv file
        target_month: Target month (1-12)
        target_year: Target year
        
    Returns:
        List of usage dictionaries filtered for target month
    """
    usage_records = []
    skipped_count = 0
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row_num, row in enumerate(reader, start=2):
                try:
                    # Validate subscription_id
                    if not row.get('subscription_id'):
                        logger.warning(f"Row {row_num}: Missing subscription_id, skipping")
                        skipped_count += 1
                        continue
                    
                    # Parse and validate date
                    usage_date_str = row.get('usage_date', '').strip()
                    if not usage_date_str:
                        logger.warning(f"Row {row_num}: Missing usage_date, skipping")
                        skipped_count += 1
                        continue
                    
                    try:
                        usage_date = datetime.strptime(usage_date_str, '%Y-%m-%d').date()
                    except ValueError:
                        logger.warning(f"Row {row_num}: Invalid usage_date '{usage_date_str}', skipping")
                        skipped_count += 1
                        continue
                    
                    # Filter for target month/year
                    if usage_date.month != target_month or usage_date.year != target_year:
                        skipped_count += 1
                        continue
                    
                    # Parse data_used_gb with default
                    try:
                        data_used_gb = float(row.get('data_used_gb', 0))
                        if data_used_gb < 0:
                            logger.warning(f"Row {row_num}: Negative data_used_gb '{data_used_gb}', setting to 0")
                            data_used_gb = 0
                    except ValueError:
                        logger.warning(f"Row {row_num}: Invalid data_used_gb '{row.get('data_used_gb')}', setting to 0")
                        data_used_gb = 0
                    
                    usage_record = {
                        'subscription_id': row['subscription_id'],
                        'usage_date': usage_date,
                        'data_used_gb': data_used_gb
                    }
                    
                    usage_records.append(usage_record)
                    
                except Exception as e:
                    logger.error(f"Row {row_num}: Error processing usage record: {e}")
                    skipped_count += 1
                    continue
                    
    except FileNotFoundError:
        logger.error(f"Usage file not found: {file_path}")
        raise
    except Exception as e:
        logger.error(f"Error reading usage file: {e}")
        raise
    
    logger.info(f"Loaded {len(usage_records)} usage records for {target_month}/{target_year} (skipped {skipped_count} invalid/out-of-range records)")
    return usage_records

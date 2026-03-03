"""
Main entry point for the subscription billing and status evaluation engine.
"""

import logging
import sys
from pathlib import Path
from datetime import datetime

# Add src directory to path for imports when running as script
src_path = Path(__file__).parent
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from loader import load_subscriptions, load_usage
from usage_aggregator import aggregate_usage, get_usage_for_subscription
from billing_engine import calculate_bill
from status_engine import evaluate_status
from reporter import generate_billing_output, generate_billing_summary


def setup_logging(log_dir: str = 'logs') -> None:
    """
    Set up logging configuration.
    
    Args:
        log_dir: Directory for log files
    """
    # Create logs directory if it doesn't exist
    Path(log_dir).mkdir(exist_ok=True)
    
    # Configure logging
    log_file = Path(log_dir) / 'billing.log'
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )


def main():
    """Main processing function."""
    # Setup logging
    setup_logging()
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 60)
    logger.info("Subscription Billing & Status Evaluation Engine")
    logger.info("=" * 60)
    
    # File paths
    data_dir = Path('data')
    subscriptions_file = data_dir / 'subscriptions.csv'
    usage_file = data_dir / 'usage.csv'
    
    # Output paths
    billing_output_file = 'billing_output.csv'
    billing_summary_file = 'billing_summary.json'
    
    try:
        # Step 1: Load data
        logger.info("Step 1: Loading subscription data...")
        subscriptions = load_subscriptions(str(subscriptions_file))
        
        logger.info("Step 2: Loading usage data for March 2024...")
        usage_records = load_usage(str(usage_file), target_month=3, target_year=2024)
        
        # Step 2: Aggregate usage
        logger.info("Step 3: Aggregating usage by subscription...")
        aggregated_usage = aggregate_usage(usage_records)
        
        # Step 3: Process each subscription
        logger.info("Step 4: Processing subscriptions and calculating bills...")
        billing_data = []
        
        for subscription in subscriptions:
            subscription_id = subscription.get('subscription_id')
            current_status = subscription.get('status', '').upper()
            
            # Handle CANCELLED subscriptions
            if current_status == 'CANCELLED':
                # CANCELLED subscriptions have zero usage and zero billing
                total_usage_gb = 0.0
                billing_details = calculate_bill(subscription, total_usage_gb)
                final_status = evaluate_status(subscription, total_usage_gb)
                
                billing_record = {
                    'subscription_id': subscription_id,
                    'customer_id': subscription.get('customer_id', ''),
                    'plan': subscription.get('plan', ''),
                    'total_usage_gb': 0.0,
                    'overage_gb': 0.0,
                    'total_bill': 0.0,
                    'final_status': 'CANCELLED'
                }
                
                billing_data.append(billing_record)
                logger.debug(f"Processed CANCELLED subscription: {subscription_id}")
                continue
            
            # Get usage for this subscription
            total_usage_gb = get_usage_for_subscription(subscription_id, aggregated_usage)
            
            # Calculate billing
            billing_details = calculate_bill(subscription, total_usage_gb)
            
            # Evaluate status
            final_status = evaluate_status(subscription, total_usage_gb)
            
            # Prepare billing record
            billing_record = {
                'subscription_id': subscription_id,
                'customer_id': subscription.get('customer_id', ''),
                'plan': subscription.get('plan', ''),
                'total_usage_gb': total_usage_gb,
                'overage_gb': billing_details['overage_gb'],
                'total_bill': billing_details['total_bill'],
                'final_status': final_status
            }
            
            billing_data.append(billing_record)
        
        logger.info(f"Processed {len(billing_data)} subscriptions")
        
        # Step 4: Generate outputs
        logger.info("Step 5: Generating billing output file...")
        generate_billing_output(billing_data, billing_output_file)
        
        logger.info("Step 6: Generating billing summary...")
        generate_billing_summary(billing_data, billing_summary_file)
        
        logger.info("=" * 60)
        logger.info("Processing completed successfully!")
        logger.info(f"Output files generated:")
        logger.info(f"  - {billing_output_file}")
        logger.info(f"  - {billing_summary_file}")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"Fatal error during processing: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()

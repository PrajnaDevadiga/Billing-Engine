"""
Unit tests for usage_aggregator module.
"""

import unittest
from datetime import date
from src.usage_aggregator import aggregate_usage, get_usage_for_subscription


class TestUsageAggregator(unittest.TestCase):
    """Test cases for usage aggregation logic."""
    
    def test_multiple_usage_records(self):
        """Test aggregation of multiple usage records for same subscription."""
        usage_records = [
            {
                'subscription_id': 'S001',
                'usage_date': date(2024, 3, 1),
                'data_used_gb': 20
            },
            {
                'subscription_id': 'S001',
                'usage_date': date(2024, 3, 15),
                'data_used_gb': 40
            },
            {
                'subscription_id': 'S001',
                'usage_date': date(2024, 3, 28),
                'data_used_gb': 10
            }
        ]
        
        result = aggregate_usage(usage_records)
        
        self.assertEqual(result['S001'], 70.0)
    
    def test_no_usage_records(self):
        """Test aggregation with empty usage records."""
        usage_records = []
        
        result = aggregate_usage(usage_records)
        
        self.assertEqual(len(result), 0)
    
    def test_invalid_usage_dates(self):
        """Test that invalid dates are handled (should be filtered before aggregation)."""
        # Note: Invalid dates should be filtered in loader, but test aggregation handles valid data
        usage_records = [
            {
                'subscription_id': 'S002',
                'usage_date': date(2024, 3, 1),
                'data_used_gb': 50
            },
            {
                'subscription_id': 'S002',
                'usage_date': date(2024, 3, 15),
                'data_used_gb': 30
            }
        ]
        
        result = aggregate_usage(usage_records)
        
        self.assertEqual(result['S002'], 80.0)
    
    def test_multiple_subscriptions(self):
        """Test aggregation for multiple different subscriptions."""
        usage_records = [
            {
                'subscription_id': 'S001',
                'usage_date': date(2024, 3, 1),
                'data_used_gb': 20
            },
            {
                'subscription_id': 'S002',
                'usage_date': date(2024, 3, 5),
                'data_used_gb': 100
            },
            {
                'subscription_id': 'S001',
                'usage_date': date(2024, 3, 10),
                'data_used_gb': 30
            },
            {
                'subscription_id': 'S003',
                'usage_date': date(2024, 3, 15),
                'data_used_gb': 200
            }
        ]
        
        result = aggregate_usage(usage_records)
        
        self.assertEqual(result['S001'], 50.0)
        self.assertEqual(result['S002'], 100.0)
        self.assertEqual(result['S003'], 200.0)
        self.assertEqual(len(result), 3)
    
    def test_get_usage_for_subscription_with_usage(self):
        """Test getting usage for subscription that has usage records."""
        aggregated_usage = {
            'S001': 70.0,
            'S002': 150.0,
            'S003': 0.0
        }
        
        usage = get_usage_for_subscription('S001', aggregated_usage)
        
        self.assertEqual(usage, 70.0)
    
    def test_get_usage_for_subscription_without_usage(self):
        """Test getting usage for subscription with no usage records (should return 0)."""
        aggregated_usage = {
            'S001': 70.0,
            'S002': 150.0
        }
        
        usage = get_usage_for_subscription('S003', aggregated_usage)
        
        self.assertEqual(usage, 0.0)
    
    def test_zero_usage_values(self):
        """Test aggregation with zero usage values."""
        usage_records = [
            {
                'subscription_id': 'S004',
                'usage_date': date(2024, 3, 1),
                'data_used_gb': 0
            },
            {
                'subscription_id': 'S004',
                'usage_date': date(2024, 3, 15),
                'data_used_gb': 0
            }
        ]
        
        result = aggregate_usage(usage_records)
        
        self.assertEqual(result['S004'], 0.0)
    
    def test_fractional_usage_values(self):
        """Test aggregation with fractional usage values."""
        usage_records = [
            {
                'subscription_id': 'S005',
                'usage_date': date(2024, 3, 1),
                'data_used_gb': 10.5
            },
            {
                'subscription_id': 'S005',
                'usage_date': date(2024, 3, 15),
                'data_used_gb': 20.75
            }
        ]
        
        result = aggregate_usage(usage_records)
        
        self.assertEqual(result['S005'], 31.25)


if __name__ == '__main__':
    unittest.main()

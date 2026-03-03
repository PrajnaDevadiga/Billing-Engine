"""
Unit tests for billing_engine module.
"""

import unittest
from src.billing_engine import calculate_bill


class TestBillingEngine(unittest.TestCase):
    """Test cases for billing calculation logic."""
    
    def test_bill_without_overage(self):
        """Test billing when usage is within limit."""
        subscription = {
            'subscription_id': 'S001',
            'monthly_fee': 499,
            'usage_limit_gb': 50,
            'status': 'ACTIVE'
        }
        total_usage_gb = 30
        
        result = calculate_bill(subscription, total_usage_gb)
        
        self.assertEqual(result['overage_gb'], 0.0)
        self.assertEqual(result['total_bill'], 499)
    
    def test_bill_with_overage(self):
        """Test billing when usage exceeds limit."""
        subscription = {
            'subscription_id': 'S002',
            'monthly_fee': 999,
            'usage_limit_gb': 200,
            'status': 'ACTIVE'
        }
        total_usage_gb = 250
        
        result = calculate_bill(subscription, total_usage_gb)
        
        expected_overage = 50.0  # 250 - 200
        expected_overage_charge = 50.0 * 10  # 500
        expected_total = 999 + expected_overage_charge  # 1499
        
        self.assertEqual(result['overage_gb'], expected_overage)
        self.assertEqual(result['total_bill'], expected_total)
    
    def test_suspended_subscription_billing(self):
        """Test that suspended subscriptions only pay monthly fee, no overage."""
        subscription = {
            'subscription_id': 'S003',
            'monthly_fee': 1999,
            'usage_limit_gb': 500,
            'status': 'SUSPENDED'
        }
        total_usage_gb = 600  # Exceeds limit
        
        result = calculate_bill(subscription, total_usage_gb)
        
        # Should have overage calculated but not charged
        self.assertEqual(result['overage_gb'], 100.0)
        # Should only pay monthly fee
        self.assertEqual(result['total_bill'], 1999)
    
    def test_cancelled_subscription_billing(self):
        """Test that cancelled subscriptions have bill = 0."""
        subscription = {
            'subscription_id': 'S004',
            'monthly_fee': 499,
            'usage_limit_gb': 50,
            'status': 'CANCELLED'
        }
        total_usage_gb = 100  # Even with high usage
        
        result = calculate_bill(subscription, total_usage_gb)
        
        self.assertEqual(result['overage_gb'], 0.0)
        self.assertEqual(result['total_bill'], 0.0)
    
    def test_exact_limit_usage(self):
        """Test billing when usage exactly equals limit."""
        subscription = {
            'subscription_id': 'S005',
            'monthly_fee': 999,
            'usage_limit_gb': 200,
            'status': 'ACTIVE'
        }
        total_usage_gb = 200
        
        result = calculate_bill(subscription, total_usage_gb)
        
        self.assertEqual(result['overage_gb'], 0.0)
        self.assertEqual(result['total_bill'], 999)
    
    def test_zero_usage(self):
        """Test billing with zero usage."""
        subscription = {
            'subscription_id': 'S006',
            'monthly_fee': 499,
            'usage_limit_gb': 50,
            'status': 'ACTIVE'
        }
        total_usage_gb = 0
        
        result = calculate_bill(subscription, total_usage_gb)
        
        self.assertEqual(result['overage_gb'], 0.0)
        self.assertEqual(result['total_bill'], 499)


if __name__ == '__main__':
    unittest.main()

"""
Unit tests for status_engine module.
"""

import unittest
from src.status_engine import evaluate_status


class TestStatusEngine(unittest.TestCase):
    """Test cases for status evaluation logic."""
    
    def test_active_to_suspended_transition(self):
        """Test that active subscription becomes suspended when usage > 150% of limit."""
        subscription = {
            'subscription_id': 'S001',
            'usage_limit_gb': 100,
            'status': 'ACTIVE'
        }
        total_usage_gb = 151  # 151% of limit
        
        final_status = evaluate_status(subscription, total_usage_gb)
        
        self.assertEqual(final_status, 'SUSPENDED')
    
    def test_suspended_to_active_transition(self):
        """Test that suspended subscription becomes active when usage <= limit."""
        subscription = {
            'subscription_id': 'S002',
            'usage_limit_gb': 200,
            'status': 'SUSPENDED'
        }
        total_usage_gb = 150  # Within limit
        
        final_status = evaluate_status(subscription, total_usage_gb)
        
        self.assertEqual(final_status, 'ACTIVE')
    
    def test_cancelled_status_unchanged(self):
        """Test that cancelled status never changes."""
        subscription = {
            'subscription_id': 'S003',
            'usage_limit_gb': 500,
            'status': 'CANCELLED'
        }
        total_usage_gb = 1000  # Even with very high usage
        
        final_status = evaluate_status(subscription, total_usage_gb)
        
        self.assertEqual(final_status, 'CANCELLED')
    
    def test_active_stays_active_below_150_percent(self):
        """Test that active subscription stays active when usage <= 150% of limit."""
        subscription = {
            'subscription_id': 'S004',
            'usage_limit_gb': 100,
            'status': 'ACTIVE'
        }
        total_usage_gb = 150  # Exactly 150% of limit
        
        final_status = evaluate_status(subscription, total_usage_gb)
        
        self.assertEqual(final_status, 'ACTIVE')
    
    def test_suspended_stays_suspended_above_limit(self):
        """Test that suspended subscription stays suspended when usage > limit."""
        subscription = {
            'subscription_id': 'S005',
            'usage_limit_gb': 200,
            'status': 'SUSPENDED'
        }
        total_usage_gb = 250  # Above limit but not reactivated yet
        
        final_status = evaluate_status(subscription, total_usage_gb)
        
        # Should stay SUSPENDED because usage > limit
        self.assertEqual(final_status, 'SUSPENDED')
    
    def test_exact_150_percent_boundary(self):
        """Test boundary condition at exactly 150%."""
        subscription = {
            'subscription_id': 'S006',
            'usage_limit_gb': 100,
            'status': 'ACTIVE'
        }
        # Test at exactly 150%
        total_usage_gb = 150.0
        
        final_status = evaluate_status(subscription, total_usage_gb)
        
        # At exactly 150%, should still be ACTIVE (only > 150% triggers suspension)
        self.assertEqual(final_status, 'ACTIVE')
    
    def test_zero_limit_edge_case(self):
        """Test edge case with zero usage limit."""
        subscription = {
            'subscription_id': 'S007',
            'usage_limit_gb': 0,
            'status': 'ACTIVE'
        }
        total_usage_gb = 10
        
        final_status = evaluate_status(subscription, total_usage_gb)
        
        # Should handle gracefully without division by zero
        self.assertIn(final_status, ['ACTIVE', 'SUSPENDED'])


if __name__ == '__main__':
    unittest.main()

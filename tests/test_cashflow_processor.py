"""
Unit tests for CashflowProcessor class
"""
import unittest
import pandas as pd
from unittest.mock import Mock
from src.cashflow_processor import CashflowProcessor


class TestCashflowProcessor(unittest.TestCase):
    """Test cases for CashflowProcessor class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.logger = Mock()
        
        # Create sample dataframes with camelCase headers
        self.principle_df = pd.DataFrame({
            'refNo': ['REF001', 'REF001', 'REF002'],
            'amount': ['100000', '200000', '150000'],
            'date': ['2025-01-01', '2025-02-01', '2025-01-15']
        })
        
        self.interest_rate_df = pd.DataFrame({
            'refNo': ['REF001', 'REF001', 'REF002'],
            'rate': ['5.25', '5.50', '4.75'],
            'effectiveDate': ['2025-01-01', '2025-06-01', '2025-01-15']
        })
        
        self.interest_payment_df = pd.DataFrame({
            'refNo': ['REF001', 'REF002'],
            'paymentAmount': ['2625.00', '1425.00'],
            'paymentDate': ['2025-01-31', '2025-02-15']
        })
        
        self.amortization_df = pd.DataFrame({
            'refNo': ['REF001', 'REF002'],
            'amortAmount': ['25000.00', '37500.00'],
            'amortDate': ['2025-03-01', '2025-04-15']
        })
        
        self.cashflow_dataframes = {
            'principle': self.principle_df,
            'interest_rate': self.interest_rate_df,
            'interest_payment': self.interest_payment_df,
            'amortization': self.amortization_df
        }
        
        self.processor = CashflowProcessor(self.cashflow_dataframes, self.logger)
    
    def test_get_cashflow_records_success(self):
        """Test successful cashflow records retrieval"""
        records = self.processor.get_cashflow_records('REF001')
        
        # Check that all cashflow types are returned
        self.assertIn('principle', records)
        self.assertIn('interest_rate', records)
        self.assertIn('interest_payment', records)
        self.assertIn('amortization', records)
        
        # Check principle records
        self.assertEqual(len(records['principle']), 2)
        self.assertEqual(records['principle'][0]['amount'], '100000')
        
        # Check interest rate records
        self.assertEqual(len(records['interest_rate']), 2)
        self.assertEqual(records['interest_rate'][0]['rate'], '5.25')
    
    def test_get_cashflow_records_no_matches(self):
        """Test cashflow records retrieval with no matches"""
        records = self.processor.get_cashflow_records('NONEXISTENT')
        
        # Should return empty lists for all types
        self.assertEqual(len(records['principle']), 0)
        self.assertEqual(len(records['interest_rate']), 0)
        self.assertEqual(len(records['interest_payment']), 0)
        self.assertEqual(len(records['amortization']), 0)
    
    def test_get_cashflow_records_partial_matches(self):
        """Test cashflow records retrieval with partial matches"""
        records = self.processor.get_cashflow_records('REF002')
        
        # REF002 should have 1 record in each type except interest_rate which has 1
        self.assertEqual(len(records['principle']), 1)
        self.assertEqual(len(records['interest_rate']), 1)
        self.assertEqual(len(records['interest_payment']), 1)
        self.assertEqual(len(records['amortization']), 1)
        
        self.assertEqual(records['principle'][0]['amount'], '150000')
        self.assertEqual(records['interest_rate'][0]['rate'], '4.75')
    
    def test_internal_method_error_handling(self):
        """Test error handling for internal processing"""
        # Create processor with None dataframes to trigger errors
        bad_processor = CashflowProcessor({
            'principle': None,
            'interest_rate': None,
            'interest_payment': None,
            'amortization': None
        }, self.logger)
        
        records = bad_processor.get_cashflow_records('REF001')
        
        # Should return empty records for all types
        for cashflow_type in records:
            self.assertEqual(len(records[cashflow_type]), 0)
    
    def test_missing_column_handling(self):
        """Test handling of missing refNo column"""
        # Create dataframe without refNo column
        bad_df = pd.DataFrame({
            'amount': ['100000'],
            'date': ['2025-01-01']
        })
        
        bad_processor = CashflowProcessor({
            'principle': bad_df,
            'interest_rate': pd.DataFrame(),
            'interest_payment': pd.DataFrame(),
            'amortization': pd.DataFrame()
        }, self.logger)
        
        result = bad_processor.get_cashflow_records('REF001')
        
        # Should return empty lists for all types
        self.assertEqual(len(result['principle']), 0)
    
    def test_vectorized_operations(self):
        """Test that vectorized operations are used efficiently"""
        # Test with larger dataset to ensure vectorized operations work
        large_df = pd.DataFrame({
            'refNo': ['REF001'] * 1000 + ['REF002'] * 1000,
            'amount': [str(i) for i in range(2000)],
            'date': ['2025-01-01'] * 2000
        })
        
        large_processor = CashflowProcessor({
            'principle': large_df,
            'interest_rate': pd.DataFrame(),
            'interest_payment': pd.DataFrame(),
            'amortization': pd.DataFrame()
        }, self.logger)
        
        result = large_processor.get_cashflow_records('REF001')
        self.assertEqual(len(result['principle']), 1000)

"""
Unit tests for FeeProcessor class
"""
import unittest
import pandas as pd
from unittest.mock import Mock
from src.fee_processor import FeeProcessor


class TestFeeProcessor(unittest.TestCase):
    """Test cases for FeeProcessor class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.logger = Mock()
        
        # Create sample fee dataframe with camelCase headers
        self.fee_df = pd.DataFrame({
            'refNo': ['REF001', 'REF001', 'REF002', 'REF003', 'REF003'],
            'feeType': ['MANAGEMENT', 'PROCESSING', 'MANAGEMENT', 'PROCESSING', 'SETTLEMENT'],
            'feeAmount': ['500.00', '100.00', '750.00', '150.00', '200.00'],
            'feeDate': ['2025-01-01', '2025-01-01', '2025-01-15', '2025-03-01', '2025-03-01']
        })
        
        self.processor = FeeProcessor(self.fee_df, self.logger)
    
    def test_get_fee_records_success(self):
        """Test successful fee records retrieval"""
        records = self.processor.get_fee_records('REF001')
        
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]['feeType'], 'MANAGEMENT')
        self.assertEqual(records[0]['feeAmount'], '500.00')
        self.assertEqual(records[1]['feeType'], 'PROCESSING')
        self.assertEqual(records[1]['feeAmount'], '100.00')
    
    def test_get_fee_records_multiple_fees(self):
        """Test fee records retrieval with multiple fees"""
        records = self.processor.get_fee_records('REF003')
        
        self.assertEqual(len(records), 2)
        fee_types = [record['feeType'] for record in records]
        self.assertIn('PROCESSING', fee_types)
        self.assertIn('SETTLEMENT', fee_types)
    
    def test_get_fee_records_single_fee(self):
        """Test fee records retrieval with single fee"""
        records = self.processor.get_fee_records('REF002')
        
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]['feeType'], 'MANAGEMENT')
        self.assertEqual(records[0]['feeAmount'], '750.00')
    
    def test_get_fee_records_no_matches(self):
        """Test fee records retrieval with no matches"""
        records = self.processor.get_fee_records('NONEXISTENT')
        
        self.assertEqual(len(records), 0)
        self.assertIsInstance(records, list)
    
    def test_get_fee_records_empty_refno(self):
        """Test fee records retrieval with empty refNo"""
        records = self.processor.get_fee_records('')
        
        self.assertEqual(len(records), 0)
    
    def test_get_fee_records_none_refno(self):
        """Test fee records retrieval with None refNo"""
        records = self.processor.get_fee_records(None)
        
        # Should handle None gracefully
        self.assertEqual(len(records), 0)
    
    def test_validation_missing_refno_column(self):
        """Test validation fails for fee data without refNo column"""
        # Create fee dataframe without refNo column
        bad_fee_df = pd.DataFrame({
            'feeType': ['MANAGEMENT'],
            'feeAmount': ['500.00'],
            'feeDate': ['2025-01-01']
        })
        
        # Should raise exception during initialization
        with self.assertRaises(Exception):
            FeeProcessor(bad_fee_df, self.logger)
    
    def test_validation_none_fee_dataframe(self):
        """Test validation fails for None fee dataframe"""
        # Should raise exception during initialization
        with self.assertRaises(Exception):
            FeeProcessor(None, self.logger)
    
    def test_validation_empty_fee_dataframe(self):
        """Test validation fails for empty fee dataframe"""
        empty_df = pd.DataFrame()
        
        # Should raise exception during initialization  
        with self.assertRaises(Exception):
            FeeProcessor(empty_df, self.logger)
    
    def test_vectorized_operations_performance(self):
        """Test vectorized operations with larger dataset"""
        # Create larger dataset to test performance
        large_fee_df = pd.DataFrame({
            'refNo': ['REF001'] * 1000 + ['REF002'] * 1000,
            'feeType': ['MANAGEMENT'] * 2000,
            'feeAmount': ['500.00'] * 2000,
            'feeDate': ['2025-01-01'] * 2000
        })
        
        large_processor = FeeProcessor(large_fee_df, self.logger)
        records = large_processor.get_fee_records('REF001')
        
        self.assertEqual(len(records), 1000)
        for record in records[:5]:  # Check first 5 records
            self.assertEqual(record['refNo'], 'REF001')
    
    def test_data_types_preservation(self):
        """Test that data types are preserved in returned records"""
        records = self.processor.get_fee_records('REF001')
        
        # Check that all values are returned as strings (from CSV loading)
        for record in records:
            for key, value in record.items():
                self.assertIsInstance(value, str)
    
    def test_optimized_string_comparison(self):
        """Test that string comparison is optimized (no type conversion)"""
        # This test ensures we're not doing unnecessary astype() conversions
        records = self.processor.get_fee_records('REF001')
        
        # Should work without type conversion errors
        self.assertEqual(len(records), 2)
        
        # Test with numeric-looking refNo to ensure string comparison works
        numeric_ref_df = pd.DataFrame({
            'refNo': ['123', '456', '123'],
            'feeType': ['MANAGEMENT', 'PROCESSING', 'SETTLEMENT'],
            'feeAmount': ['100.00', '200.00', '300.00'],
            'feeDate': ['2025-01-01', '2025-01-02', '2025-01-03']
        })
        
        numeric_processor = FeeProcessor(numeric_ref_df, self.logger)
        numeric_records = numeric_processor.get_fee_records('123')
        
        self.assertEqual(len(numeric_records), 2)
    
    def test_validation_key_error_handling(self):
        """Test validation handles missing refNo column correctly"""
        # Create dataframe with different column name
        bad_df = pd.DataFrame({
            'reference': ['REF001'],  # Wrong column name
            'feeType': ['MANAGEMENT'],
            'feeAmount': ['500.00']
        })
        
        # Should raise exception during initialization
        with self.assertRaises(Exception):
            FeeProcessor(bad_df, self.logger)
    
    def test_general_exception_handling(self):
        """Test general exception handling"""
        # Force an exception by making the dataframe access fail
        self.processor.fee_df = "invalid_dataframe"
        
        records = self.processor.get_fee_records('REF001')
        self.assertEqual(len(records), 0)
        self.logger.error.assert_called()
    
    def test_logging_debug_info(self):
        """Test that debug information is logged"""
        records = self.processor.get_fee_records('REF001')
        
        # Should log debug info about number of records found
        self.logger.debug.assert_called()

"""
Unit tests for CalendarProcessor class
"""
import unittest
import pandas as pd
from unittest.mock import Mock
from src.calendar_processor import CalendarProcessor


class TestCalendarProcessor(unittest.TestCase):
    """Test cases for CalendarProcessor class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.logger = Mock()
        
        # Create sample calendar dataframe with camelCase headers
        self.calendar_df = pd.DataFrame({
            'refNo': ['REF001', 'REF001', 'REF002', 'REF003'],
            'calendarType': ['BUSINESS', 'BUSINESS', 'SETTLEMENT', 'PAYMENT'],
            'holidayDate': ['2025-01-01', '2025-07-04', '2025-01-15', '2025-03-01'],
            'description': ['New Year', 'Independence Day', 'MLK Day', 'Weekend']
        })
        
        self.processor = CalendarProcessor(self.calendar_df, self.logger)
    
    def test_get_calendar_records_success(self):
        """Test successful calendar records retrieval"""
        records = self.processor.get_calendar_records('REF001')
        
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]['calendarType'], 'BUSINESS')
        self.assertEqual(records[0]['description'], 'New Year')
        self.assertEqual(records[1]['description'], 'Independence Day')
    
    def test_get_calendar_records_single_match(self):
        """Test calendar records retrieval with single match"""
        records = self.processor.get_calendar_records('REF002')
        
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]['calendarType'], 'SETTLEMENT')
        self.assertEqual(records[0]['description'], 'MLK Day')
    
    def test_get_calendar_records_no_matches(self):
        """Test calendar records retrieval with no matches"""
        records = self.processor.get_calendar_records('NONEXISTENT')
        
        self.assertEqual(len(records), 0)
        self.assertIsInstance(records, list)
    
    def test_get_calendar_records_empty_refno(self):
        """Test calendar records retrieval with empty refNo"""
        records = self.processor.get_calendar_records('')
        
        self.assertEqual(len(records), 0)
    
    def test_get_calendar_records_none_refno(self):
        """Test calendar records retrieval with None refNo"""
        records = self.processor.get_calendar_records(None)
        
        # Should handle None gracefully
        self.assertEqual(len(records), 0)
    
    def test_missing_refno_column(self):
        """Test handling of calendar data without refNo column"""
        # Create calendar dataframe without refNo column
        bad_calendar_df = pd.DataFrame({
            'calendarType': ['BUSINESS'],
            'holidayDate': ['2025-01-01'],
            'description': ['New Year']
        })
        
        bad_processor = CalendarProcessor(bad_calendar_df, self.logger)
        records = bad_processor.get_calendar_records('REF001')
        
        self.assertEqual(len(records), 0)
        self.logger.error.assert_called()
    
    def test_none_calendar_dataframe(self):
        """Test handling of None calendar dataframe"""
        none_processor = CalendarProcessor(None, self.logger)
        records = none_processor.get_calendar_records('REF001')
        
        self.assertEqual(len(records), 0)
    
    def test_empty_calendar_dataframe(self):
        """Test handling of empty calendar dataframe"""
        empty_df = pd.DataFrame()
        empty_processor = CalendarProcessor(empty_df, self.logger)
        records = empty_processor.get_calendar_records('REF001')
        
        self.assertEqual(len(records), 0)
    
    def test_vectorized_operations_performance(self):
        """Test vectorized operations with larger dataset"""
        # Create larger dataset to test performance
        large_calendar_df = pd.DataFrame({
            'refNo': ['REF001'] * 500 + ['REF002'] * 500 + ['REF003'] * 500,
            'calendarType': ['BUSINESS'] * 1500,
            'holidayDate': ['2025-01-01'] * 1500,
            'description': ['Test'] * 1500
        })
        
        large_processor = CalendarProcessor(large_calendar_df, self.logger)
        records = large_processor.get_calendar_records('REF001')
        
        self.assertEqual(len(records), 500)
        for record in records[:5]:  # Check first 5 records
            self.assertEqual(record['refNo'], 'REF001')
    
    def test_data_types_preservation(self):
        """Test that data types are preserved in returned records"""
        records = self.processor.get_calendar_records('REF001')
        
        # Check that all values are returned as strings (from CSV loading)
        for record in records:
            for key, value in record.items():
                self.assertIsInstance(value, str)
    
    def test_error_handling_general_exception(self):
        """Test general exception handling"""
        # Force an exception by making the dataframe access fail
        self.processor.calendar_df = "invalid_dataframe"
        
        records = self.processor.get_calendar_records('REF001')
        self.assertEqual(len(records), 0)
        self.logger.error.assert_called()
    
    def test_logging_debug_info(self):
        """Test that debug information is logged"""
        records = self.processor.get_calendar_records('REF001')
        
        # Should log debug info about number of records found
        self.logger.debug.assert_called()

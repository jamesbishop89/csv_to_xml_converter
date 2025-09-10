"""
Unit tests for DataLoader class
"""
import unittest
import tempfile
import os
import pandas as pd
from unittest.mock import Mock, patch
from src.data_loader import DataLoader
from src.config import Config


class TestDataLoader(unittest.TestCase):
    """Test cases for DataLoader class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.logger = Mock()
        
        # Create sample CSV files with camelCase headers
        self.create_sample_files()
        
        self.config = Config(
            trade_file=self.trade_file,
            principle_file=self.principle_file,
            interest_rate_file=self.interest_rate_file,
            interest_payment_file=self.interest_payment_file,
            amortization_file=self.amortization_file,
            calendar_file=self.calendar_file,
            fee_file=self.fee_file,
            output_dir=self.temp_dir
        )
    
    def create_sample_files(self):
        """Create sample CSV files"""
        # Trade file
        self.trade_file = os.path.join(self.temp_dir, "trade.csv")
        with open(self.trade_file, 'w') as f:
            f.write("ticketNo,refNo,tradeType,amount\n")
            f.write("T001,REF001,BUY,1000000\n")
        
        # Principle file
        self.principle_file = os.path.join(self.temp_dir, "principle.csv")
        with open(self.principle_file, 'w') as f:
            f.write("refNo,amount,date\n")
            f.write("REF001,100000,2025-01-01\n")
        
        # Interest rate file
        self.interest_rate_file = os.path.join(self.temp_dir, "interestRate.csv")
        with open(self.interest_rate_file, 'w') as f:
            f.write("refNo,rate,effectiveDate\n")
            f.write("REF001,5.25,2025-01-01\n")
        
        # Interest payment file
        self.interest_payment_file = os.path.join(self.temp_dir, "interestPayment.csv")
        with open(self.interest_payment_file, 'w') as f:
            f.write("refNo,paymentAmount,paymentDate\n")
            f.write("REF001,2625.00,2025-01-31\n")
        
        # Amortization file
        self.amortization_file = os.path.join(self.temp_dir, "amortization.csv")
        with open(self.amortization_file, 'w') as f:
            f.write("refNo,amortAmount,amortDate\n")
            f.write("REF001,25000.00,2025-03-01\n")
        
        # Calendar file
        self.calendar_file = os.path.join(self.temp_dir, "calendar.csv")
        with open(self.calendar_file, 'w') as f:
            f.write("refNo,calendarType,holidayDate,description\n")
            f.write("REF001,BUSINESS,2025-01-01,New Year\n")
        
        # Fee file
        self.fee_file = os.path.join(self.temp_dir, "fee.csv")
        with open(self.fee_file, 'w') as f:
            f.write("refNo,feeType,feeAmount,feeDate\n")
            f.write("REF001,MANAGEMENT,500.00,2025-01-01\n")
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_load_data_success(self):
        """Test successful data loading"""
        data_loader = DataLoader(self.config, self.logger)
        data = data_loader.load_data()
        
        # Check that all data frames are loaded
        self.assertIsInstance(data['trade'], pd.DataFrame)
        self.assertIsInstance(data['principle'], pd.DataFrame)
        self.assertIsInstance(data['interest_rate'], pd.DataFrame)
        self.assertIsInstance(data['interest_payment'], pd.DataFrame)
        self.assertIsInstance(data['amortization'], pd.DataFrame)
        self.assertIsInstance(data['calendar'], pd.DataFrame)
        self.assertIsInstance(data['fee'], pd.DataFrame)
        
        # Check data content
        self.assertEqual(len(data['trade']), 1)
        self.assertEqual(data['trade'].iloc[0]['ticketNo'], 'T001')
        self.assertEqual(data['trade'].iloc[0]['refNo'], 'REF001')
    
    def test_config_validation_prevents_bad_files(self):
        """Test that config validation prevents bad file usage"""
        # This test verifies that config validation catches bad files
        # before they reach the data loader
        
        # Try to create config with non-existent file - should fail at config level
        with self.assertRaises(Exception):
            bad_config = Config(
                trade_file="nonexistent.csv",
                principle_file=self.principle_file,
                interest_rate_file=self.interest_rate_file,
                interest_payment_file=self.interest_payment_file,
                amortization_file=self.amortization_file,
                calendar_file=self.calendar_file,
                fee_file=self.fee_file,
                output_dir=self.temp_dir
            )
    
    @patch('pandas.read_csv')
    def test_load_data_pandas_error(self, mock_read_csv):
        """Test data loading with pandas error"""
        # Mock pandas to raise an error
        mock_read_csv.side_effect = pd.errors.EmptyDataError("No data")
        
        data_loader = DataLoader(self.config, self.logger)
        
        with self.assertRaises(Exception):
            data_loader.load_data()
    
    def test_production_settings_usage(self):
        """Test that production settings are used during CSV loading"""
        data_loader = DataLoader(self.config, self.logger)
        
        # Mock pandas.read_csv to verify production settings are used
        with patch('pandas.read_csv') as mock_read_csv:
            mock_read_csv.return_value = pd.DataFrame({'test': ['data']})
            
            # Trigger CSV loading by calling load_data
            try:
                data_loader.load_data()
            except:
                pass  # We just want to check the call was made with right params
            
            # Verify production settings were used in at least one call
            call_found = False
            for call in mock_read_csv.call_args_list:
                if call[1].get('dtype') == str and call[1].get('na_filter') == False:
                    call_found = True
                    break
            
            self.assertTrue(call_found, "Production settings not found in pandas.read_csv calls")

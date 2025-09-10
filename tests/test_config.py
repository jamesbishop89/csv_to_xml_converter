"""
Unit tests for Config class
"""
import unittest
import tempfile
import os
from pathlib import Path
from src.config import Config, CSVToXMLConverterError


class TestConfig(unittest.TestCase):
    """Test cases for Config class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        
        # Create sample CSV files
        self.trade_file = os.path.join(self.temp_dir, "trade.csv")
        self.principle_file = os.path.join(self.temp_dir, "principle.csv")
        self.interest_rate_file = os.path.join(self.temp_dir, "interestRate.csv")
        self.interest_payment_file = os.path.join(self.temp_dir, "interestPayment.csv")
        self.amortization_file = os.path.join(self.temp_dir, "amortization.csv")
        self.calendar_file = os.path.join(self.temp_dir, "calendar.csv")
        self.fee_file = os.path.join(self.temp_dir, "fee.csv")
        
        # Create sample files with content
        for file_path in [self.trade_file, self.principle_file, self.interest_rate_file, 
                         self.interest_payment_file, self.amortization_file, 
                         self.calendar_file, self.fee_file]:
            with open(file_path, 'w') as f:
                f.write("header1,header2\ndata1,data2\n")
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_config_initialization_success(self):
        """Test successful config initialization"""
        config = Config(
            trade_file=self.trade_file,
            principle_file=self.principle_file,
            interest_rate_file=self.interest_rate_file,
            interest_payment_file=self.interest_payment_file,
            amortization_file=self.amortization_file,
            calendar_file=self.calendar_file,
            fee_file=self.fee_file,
            output_dir=self.temp_dir
        )
        
        assert config.trade_file == self.trade_file
        assert config.principle_file == self.principle_file
        assert config.output_dir == self.temp_dir
    
    def test_config_missing_file(self):
        """Test config with missing file"""
        with self.assertRaises(CSVToXMLConverterError):
            Config(
                trade_file="nonexistent.csv",
                principle_file=self.principle_file,
                interest_rate_file=self.interest_rate_file,
                interest_payment_file=self.interest_payment_file,
                amortization_file=self.amortization_file,
                calendar_file=self.calendar_file,
                fee_file=self.fee_file,
                output_dir=self.temp_dir
            )
    
    def test_config_empty_file(self):
        """Test config with empty file"""
        empty_file = os.path.join(self.temp_dir, "empty.csv")
        with open(empty_file, 'w') as f:
            f.write("")
        
        with self.assertRaises(CSVToXMLConverterError):
            Config(
                trade_file=empty_file,
                principle_file=self.principle_file,
                interest_rate_file=self.interest_rate_file,
                interest_payment_file=self.interest_payment_file,
                amortization_file=self.amortization_file,
                calendar_file=self.calendar_file,
                fee_file=self.fee_file,
                output_dir=self.temp_dir
            )
    
    def test_config_directory_creation(self):
        """Test output directory creation"""
        new_output_dir = os.path.join(self.temp_dir, "new_output")
        
        config = Config(
            trade_file=self.trade_file,
            principle_file=self.principle_file,
            interest_rate_file=self.interest_rate_file,
            interest_payment_file=self.interest_payment_file,
            amortization_file=self.amortization_file,
            calendar_file=self.calendar_file,
            fee_file=self.fee_file,
            output_dir=new_output_dir
        )
        
        assert config.output_dir == new_output_dir
        # Directory should be created during config validation

"""
Unit tests for Converter class
"""
import unittest
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import pandas as pd

from src.converter import CSVToXMLConverter
from src.config import Config


class TestCSVToXMLConverter(unittest.TestCase):
    """Test cases for CSVToXMLConverter class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.logger = Mock()
        
        # Create sample CSV files
        self.create_sample_files()
        
        # Create config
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
        
        self.converter = CSVToXMLConverter(self.config, self.logger)
    
    def create_sample_files(self):
        """Create sample CSV files with camelCase headers"""
        # Trade file
        self.trade_file = os.path.join(self.temp_dir, "trade.csv")
        with open(self.trade_file, 'w') as f:
            f.write("ticketNo,refNo,tradeType,amount\n")
            f.write("T001,REF001,BUY,1000000\n")
            f.write("T002,REF002,SELL,2000000\n")
        
        # Other files
        files_content = {
            "principle.csv": "refNo,amount,date\nREF001,100000,2025-01-01\n",
            "interestRate.csv": "refNo,rate,effectiveDate\nREF001,5.25,2025-01-01\n", 
            "interestPayment.csv": "refNo,paymentAmount,paymentDate\nREF001,2625.00,2025-01-31\n",
            "amortization.csv": "refNo,amortAmount,amortDate\nREF001,25000.00,2025-03-01\n",
            "calendar.csv": "refNo,calendarType,holidayDate,description\nREF001,BUSINESS,2025-01-01,New Year\n",
            "fee.csv": "refNo,feeType,feeAmount,feeDate\nREF001,MANAGEMENT,500.00,2025-01-01\n"
        }
        
        for filename, content in files_content.items():
            filepath = os.path.join(self.temp_dir, filename)
            with open(filepath, 'w') as f:
                f.write(content)
            
            # Set the appropriate attribute based on filename
            if filename == "principle.csv":
                self.principle_file = filepath
            elif filename == "interestRate.csv":
                self.interest_rate_file = filepath
            elif filename == "interestPayment.csv":
                self.interest_payment_file = filepath
            elif filename == "amortization.csv":
                self.amortization_file = filepath
            elif filename == "calendar.csv":
                self.calendar_file = filepath
            elif filename == "fee.csv":
                self.fee_file = filepath
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    @patch('src.converter.DataLoader')
    @patch('src.converter.CashflowProcessor')
    @patch('src.converter.CalendarProcessor')
    @patch('src.converter.FeeProcessor')
    @patch('src.converter.XMLGenerator')
    def test_convert_success(self, mock_xml_gen, mock_fee_proc, mock_cal_proc, mock_cash_proc, mock_data_loader):
        """Test successful conversion"""
        # Mock data loader
        mock_trade_data = pd.DataFrame({
            'ticketNo': ['T001', 'T002'],
            'refNo': ['REF001', 'REF002'],
            'tradeType': ['BUY', 'SELL'],
            'amount': ['1000000', '2000000']
        })
        
        mock_data_loader_instance = Mock()
        mock_data_loader_instance.load_data.return_value = {
            'trade': mock_trade_data,
            'principle': pd.DataFrame(),
            'interest_rate': pd.DataFrame(),
            'interest_payment': pd.DataFrame(),
            'amortization': pd.DataFrame(),
            'calendar': pd.DataFrame(),
            'fee': pd.DataFrame()
        }
        mock_data_loader.return_value = mock_data_loader_instance
        
        # Mock processors
        mock_cash_proc.return_value = Mock()
        mock_cal_proc.return_value = Mock()
        mock_fee_proc.return_value = Mock()
        
        # Mock XML generator
        mock_xml_gen_instance = Mock()
        mock_trade_elem = Mock()
        mock_xml_gen_instance.create_trade_xml.return_value = mock_trade_elem
        mock_xml_gen_instance.prettify_xml.return_value = "<?xml version='1.0'?><trade></trade>"
        mock_xml_gen.return_value = mock_xml_gen_instance
        
        # Run conversion
        self.converter.convert()
        
        # Verify processors were created
        mock_data_loader.assert_called_once()
        mock_cash_proc.assert_called_once()
        mock_cal_proc.assert_called_once()
        mock_fee_proc.assert_called_once()
        mock_xml_gen.assert_called_once()
        
        # Verify XML generation was called for each trade
        self.assertEqual(mock_xml_gen_instance.create_trade_xml.call_count, 2)
        
        # Verify files were created
        output_files = list(Path(self.temp_dir).glob("*.xml"))
        self.assertEqual(len(output_files), 2)
    
    @patch('src.converter.DataLoader')
    def test_convert_no_trade_data(self, mock_data_loader):
        """Test conversion with no trade data"""
        # Mock data loader to return empty trade data
        mock_data_loader_instance = Mock()
        mock_data_loader_instance.load_data.return_value = {
            'trade': pd.DataFrame(),  # Empty trade data
            'principle': pd.DataFrame(),
            'interest_rate': pd.DataFrame(),
            'interest_payment': pd.DataFrame(),
            'amortization': pd.DataFrame(),
            'calendar': pd.DataFrame(),
            'fee': pd.DataFrame()
        }
        mock_data_loader.return_value = mock_data_loader_instance
        
        # Should raise error for empty trade data
        with self.assertRaises(Exception):
            self.converter.convert()
    
    @patch('src.converter.DataLoader')
    def test_convert_data_loader_failure(self, mock_data_loader):
        """Test conversion with data loader failure"""
        # Mock data loader to raise exception
        mock_data_loader.side_effect = Exception("Data loading failed")
        
        with self.assertRaises(Exception):
            self.converter.convert()
    
    @patch('src.converter.DataLoader')
    @patch('src.converter.XMLGenerator')
    def test_convert_xml_generation_failure(self, mock_xml_gen, mock_data_loader):
        """Test conversion with XML generation failure"""
        # Mock successful data loading
        mock_trade_data = pd.DataFrame({
            'ticketNo': ['T001'],
            'refNo': ['REF001'],
            'tradeType': ['BUY']
        })
        
        mock_data_loader_instance = Mock()
        mock_data_loader_instance.load_data.return_value = {
            'trade': mock_trade_data,
            'principle': pd.DataFrame({'refNo': ['REF001'], 'amount': ['100']}),
            'interest_rate': pd.DataFrame({'refNo': ['REF001'], 'rate': ['5.0']}),
            'interest_payment': pd.DataFrame({'refNo': ['REF001'], 'payment': ['100']}),
            'amortization': pd.DataFrame({'refNo': ['REF001'], 'amount': ['100']}),
            'calendar': pd.DataFrame({'refNo': ['REF001'], 'type': ['BUSINESS']}),
            'fee': pd.DataFrame({'refNo': ['REF001'], 'type': ['MANAGEMENT']})
        }
        mock_data_loader.return_value = mock_data_loader_instance
        
        # Mock XML generator to raise exception
        mock_xml_gen_instance = Mock()
        mock_xml_gen_instance.create_trade_xml.side_effect = Exception("XML generation failed")
        mock_xml_gen.return_value = mock_xml_gen_instance
        
        # Should continue processing despite XML generation error
        self.converter.convert()
        
        # Should log error but not fail completely
        self.logger.error.assert_called()
    
    @patch('src.converter.DataLoader')
    @patch('src.converter.CashflowProcessor')
    @patch('src.converter.CalendarProcessor')
    @patch('src.converter.FeeProcessor')
    @patch('src.converter.XMLGenerator')
    def test_convert_missing_ticketno(self, mock_xml_gen, mock_fee_proc, mock_cal_proc, mock_cash_proc, mock_data_loader):
        """Test conversion with missing TICKETNO"""
        # Mock trade data without TICKETNO
        mock_trade_data = pd.DataFrame({
            'refNo': ['REF001'],
            'tradeType': ['BUY'],
            'amount': ['1000000']
            # No ticketNo
        })
        
        mock_data_loader_instance = Mock()
        mock_data_loader_instance.load_data.return_value = {
            'trade': mock_trade_data,
            'principle': pd.DataFrame(),
            'interest_rate': pd.DataFrame(),
            'interest_payment': pd.DataFrame(),
            'amortization': pd.DataFrame(),
            'calendar': pd.DataFrame(),
            'fee': pd.DataFrame()
        }
        mock_data_loader.return_value = mock_data_loader_instance
        
        # Mock processors and XML generator
        mock_cash_proc.return_value = Mock()
        mock_cal_proc.return_value = Mock()
        mock_fee_proc.return_value = Mock()
        
        mock_xml_gen_instance = Mock()
        mock_xml_gen_instance.create_trade_xml.return_value = Mock()
        mock_xml_gen_instance.prettify_xml.return_value = "<?xml version='1.0'?><trade></trade>"
        mock_xml_gen.return_value = mock_xml_gen_instance
        
        # Run conversion
        self.converter.convert()
        
        # Should create file with fallback name
        output_files = list(Path(self.temp_dir).glob("*.xml"))
        self.assertEqual(len(output_files), 1)
        
        # Should log warning about missing TICKETNO
        self.logger.warning.assert_called()
    
    @patch('src.converter.DataLoader')
    def test_convert_validates_loaded_data(self, mock_data_loader):
        """Test that conversion validates loaded data"""
        # Mock data loader to return None data
        mock_data_loader_instance = Mock()
        mock_data_loader_instance.load_data.return_value = None
        mock_data_loader.return_value = mock_data_loader_instance
        
        with self.assertRaises(Exception):
            self.converter.convert()
    
    @patch('src.converter.DataLoader')
    @patch('src.converter.CashflowProcessor')
    @patch('src.converter.CalendarProcessor')
    @patch('src.converter.FeeProcessor')
    @patch('src.converter.XMLGenerator')
    def test_convert_comprehensive_logging(self, mock_xml_gen, mock_fee_proc, mock_cal_proc, mock_cash_proc, mock_data_loader):
        """Test comprehensive logging during conversion"""
        # Mock successful conversion with 2 trades
        mock_trade_data = pd.DataFrame({
            'ticketNo': ['T001', 'T002'],
            'refNo': ['REF001', 'REF002']
        })
        
        mock_data_loader_instance = Mock()
        mock_data_loader_instance.load_data.return_value = {
            'trade': mock_trade_data,
            'principle': pd.DataFrame(),
            'interest_rate': pd.DataFrame(),
            'interest_payment': pd.DataFrame(),
            'amortization': pd.DataFrame(),
            'calendar': pd.DataFrame(),
            'fee': pd.DataFrame()
        }
        mock_data_loader.return_value = mock_data_loader_instance
        
        # Mock processors and XML generator
        mock_cash_proc.return_value = Mock()
        mock_cal_proc.return_value = Mock()
        mock_fee_proc.return_value = Mock()
        
        mock_xml_gen_instance = Mock()
        mock_xml_gen_instance.create_trade_xml.return_value = Mock()
        mock_xml_gen_instance.prettify_xml.return_value = "<?xml version='1.0'?><trade></trade>"
        mock_xml_gen.return_value = mock_xml_gen_instance
        
        # Run conversion
        self.converter.convert()
        
        # Check that comprehensive completion logging occurred
        info_calls = [call.args[0] for call in self.logger.info.call_args_list]
        
        # Should log completion with statistics
        completion_logs = [log for log in info_calls if "Processed:" in log and "Errors:" in log]
        self.assertTrue(len(completion_logs) > 0)

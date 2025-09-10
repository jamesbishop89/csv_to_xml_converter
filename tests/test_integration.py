"""
Integration tests for the complete CSV to XML conversion process
"""
import unittest
import tempfile
import os
import pandas as pd
from pathlib import Path
import xml.etree.ElementTree as ET
import logging

from src.config import Config
from src.converter import CSVToXMLConverter


class TestIntegration(unittest.TestCase):
    """Integration tests for complete conversion process"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.output_dir = os.path.join(self.temp_dir, "output")
        
        # Create comprehensive test data with camelCase headers
        self.create_comprehensive_test_data()
        
        # Create config
        self.config = Config(
            trade_file=self.trade_file,
            principle_file=self.principle_file,
            interest_rate_file=self.interest_rate_file,
            interest_payment_file=self.interest_payment_file,
            amortization_file=self.amortization_file,
            calendar_file=self.calendar_file,
            fee_file=self.fee_file,
            output_dir=self.output_dir
        )
        
        # Create logger
        self.logger = logging.getLogger("test_logger")
        self.logger.setLevel(logging.DEBUG)
        
        # Create converter
        self.converter = CSVToXMLConverter(self.config, self.logger)
    
    def create_comprehensive_test_data(self):
        """Create comprehensive test data for integration testing"""
        # Trade data
        self.trade_file = os.path.join(self.temp_dir, "trade.csv")
        trade_data = """ticketNo,refNo,tradeType,amount,currency,counterparty
T001,REF001,BUY,1000000,USD,BANK_A
T002,REF002,SELL,2000000,EUR,BANK_B
T003,REF003,BUY,1500000,GBP,BANK_C"""
        
        with open(self.trade_file, 'w') as f:
            f.write(trade_data)
        
        # Principle data
        self.principle_file = os.path.join(self.temp_dir, "principle.csv")
        principle_data = """refNo,amount,date,description
REF001,100000,2025-01-01,Initial principal
REF001,200000,2025-02-01,Additional principal
REF002,150000,2025-01-15,Principal payment
REF003,300000,2025-03-01,Large principal"""
        
        with open(self.principle_file, 'w') as f:
            f.write(principle_data)
        
        # Interest rate data
        self.interest_rate_file = os.path.join(self.temp_dir, "interestRate.csv")
        interest_rate_data = """refNo,rate,effectiveDate,rateType
REF001,5.25,2025-01-01,FIXED
REF001,5.50,2025-06-01,FIXED
REF002,4.75,2025-01-15,FLOATING
REF003,6.00,2025-03-01,FIXED"""
        
        with open(self.interest_rate_file, 'w') as f:
            f.write(interest_rate_data)
        
        # Interest payment data
        self.interest_payment_file = os.path.join(self.temp_dir, "interestPayment.csv")
        interest_payment_data = """refNo,paymentAmount,paymentDate,paymentType
REF001,2625.00,2025-01-31,MONTHLY
REF001,2750.00,2025-07-31,MONTHLY
REF002,1425.00,2025-02-15,QUARTERLY
REF003,4500.00,2025-03-31,ANNUAL"""
        
        with open(self.interest_payment_file, 'w') as f:
            f.write(interest_payment_data)
        
        # Amortization data
        self.amortization_file = os.path.join(self.temp_dir, "amortization.csv")
        amortization_data = """refNo,amortAmount,amortDate,amortType
REF001,25000.00,2025-03-01,SCHEDULED
REF001,25000.00,2025-09-01,SCHEDULED
REF002,37500.00,2025-04-15,PREPAYMENT
REF003,50000.00,2025-06-01,SCHEDULED"""
        
        with open(self.amortization_file, 'w') as f:
            f.write(amortization_data)
        
        # Calendar data
        self.calendar_file = os.path.join(self.temp_dir, "calendar.csv")
        calendar_data = """refNo,calendarType,holidayDate,description,businessDay
REF001,BUSINESS,2025-01-01,New Year,N
REF001,BUSINESS,2025-07-04,Independence Day,N
REF002,SETTLEMENT,2025-01-15,MLK Day,N
REF003,PAYMENT,2025-03-01,Weekend,N"""
        
        with open(self.calendar_file, 'w') as f:
            f.write(calendar_data)
        
        # Fee data
        self.fee_file = os.path.join(self.temp_dir, "fee.csv")
        fee_data = """refNo,feeType,feeAmount,feeDate,feeCurrency
REF001,MANAGEMENT,500.00,2025-01-01,USD
REF001,PROCESSING,100.00,2025-01-01,USD
REF002,MANAGEMENT,750.00,2025-01-15,EUR
REF003,PROCESSING,150.00,2025-03-01,GBP
REF003,SETTLEMENT,200.00,2025-03-01,GBP"""
        
        with open(self.fee_file, 'w') as f:
            f.write(fee_data)
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_end_to_end_conversion(self):
        """Test complete end-to-end conversion process"""
        # Run the conversion
        self.converter.convert()
        
        # Check that output files were created
        output_files = list(Path(self.output_dir).glob("*.xml"))
        self.assertEqual(len(output_files), 3)  # 3 trade records
        
        # Check that files have expected names
        expected_files = ["T001_REF001.xml", "T002_REF002.xml", "T003_REF003.xml"]
        actual_filenames = [f.name for f in output_files]
        
        for expected_file in expected_files:
            self.assertIn(expected_file, actual_filenames)
    
    def test_xml_structure_correctness(self):
        """Test that generated XML has correct structure"""
        # Run conversion
        self.converter.convert()
        
        # Read and parse one of the generated XML files
        xml_file = Path(self.output_dir) / "T001_REF001.xml"
        self.assertTrue(xml_file.exists())
        
        # Parse XML
        tree = ET.parse(xml_file)
        root = tree.getroot()
        
        # Check root element
        self.assertEqual(root.tag, "trade")
        
        # Check trade fields are present
        ticket_no = root.find("ticketNo")
        self.assertIsNotNone(ticket_no)
        self.assertEqual(ticket_no.text, "T001")
        
        trade_type = root.find("tradeType")
        self.assertIsNotNone(trade_type)
        self.assertEqual(trade_type.text, "BUY")
        
        # Check that refNo is now included in trade fields
        ref_no = root.find("refNo")
        self.assertIsNotNone(ref_no)
        self.assertEqual(ref_no.text, "REF001")
        
        # Check calendars section
        calendars = root.find("calendars")
        self.assertIsNotNone(calendars)
        
        calendar_records = calendars.findall("calendar")
        self.assertEqual(len(calendar_records), 2)  # REF001 has 2 calendar entries
        
        # Check cashflows section
        cashflows = root.find("cashflows")
        self.assertIsNotNone(cashflows)
        
        # Check specific cashflow types (camelCase)
        principle_flows = cashflows.find("principleFlows")
        self.assertIsNotNone(principle_flows)
        
        interest_rate_flows = cashflows.find("interestRateFlows")
        self.assertIsNotNone(interest_rate_flows)
        
        interest_payment_flows = cashflows.find("interestPaymentFlows")
        self.assertIsNotNone(interest_payment_flows)
        
        amortization_flows = cashflows.find("amortizationFlows")
        self.assertIsNotNone(amortization_flows)
        
        # Check fees section
        fees = root.find("fees")
        self.assertIsNotNone(fees)
        
        fee_records = fees.findall("fee")
        self.assertEqual(len(fee_records), 2)  # REF001 has 2 fee entries
    
    def test_data_linking_correctness(self):
        """Test that data is correctly linked by refNo"""
        # Run conversion
        self.converter.convert()
        
        # Parse T001_REF001.xml (refNo=REF001)
        xml_file = Path(self.output_dir) / "T001_REF001.xml"
        tree = ET.parse(xml_file)
        root = tree.getroot()
        
        # Check principle flows for REF001 (should have 2 records)
        cashflows = root.find("cashflows")
        principle_flows = cashflows.find("principleFlows")
        
        if principle_flows is not None:
            principle_records = principle_flows.findall("principleFlow")
            self.assertEqual(len(principle_records), 2)
            
            # Check amounts match test data
            amounts = [record.find("amount").text for record in principle_records]
            self.assertIn("100000", amounts)
            self.assertIn("200000", amounts)
            
            # Check that refNo is excluded from individual records
            for record in principle_records:
                ref_no_elem = record.find("refNo")
                self.assertIsNone(ref_no_elem)
        else:
            self.fail("principleFlows section not found in XML")
    
    def test_error_resilience(self):
        """Test that conversion is resilient to data issues"""
        # Create trade data with missing refNo
        problematic_trade_file = os.path.join(self.temp_dir, "problematic_trade.csv")
        with open(problematic_trade_file, 'w') as f:
            f.write("ticketNo,refNo,tradeType,amount\n")
            f.write("T001,REF001,BUY,1000000\n")
            f.write("T002,,SELL,2000000\n")  # Missing refNo
            f.write("T003,REF003,BUY,1500000\n")
        
        # Update config to use problematic file
        problematic_config = Config(
            trade_file=problematic_trade_file,
            principle_file=self.principle_file,
            interest_rate_file=self.interest_rate_file,
            interest_payment_file=self.interest_payment_file,
            amortization_file=self.amortization_file,
            calendar_file=self.calendar_file,
            fee_file=self.fee_file,
            output_dir=self.output_dir
        )
        
        problematic_converter = CSVToXMLConverter(problematic_config, self.logger)
        
        # Should still complete conversion
        problematic_converter.convert()
        
        # Should still create XML files
        output_files = list(Path(self.output_dir).glob("*.xml"))
        self.assertEqual(len(output_files), 3)
    
    def test_empty_data_handling(self):
        """Test handling of empty data sections"""
        # Create minimal data with some empty sections
        minimal_trade_file = os.path.join(self.temp_dir, "minimal_trade.csv")
        with open(minimal_trade_file, 'w') as f:
            f.write("ticketNo,refNo,tradeType\n")
            f.write("T001,REF001,BUY\n")
        
        # Create empty files
        empty_files = ["principle.csv", "interestRate.csv", "interestPayment.csv", 
                      "amortization.csv", "calendar.csv", "fee.csv"]
        
        for filename in empty_files:
            filepath = os.path.join(self.temp_dir, f"empty_{filename}")
            with open(filepath, 'w') as f:
                f.write("refNo\nREF001\n")  # Header with one data row
        
        # Update config
        minimal_config = Config(
            trade_file=minimal_trade_file,
            principle_file=os.path.join(self.temp_dir, "empty_principle.csv"),
            interest_rate_file=os.path.join(self.temp_dir, "empty_interestRate.csv"),
            interest_payment_file=os.path.join(self.temp_dir, "empty_interestPayment.csv"),
            amortization_file=os.path.join(self.temp_dir, "empty_amortization.csv"),
            calendar_file=os.path.join(self.temp_dir, "empty_calendar.csv"),
            fee_file=os.path.join(self.temp_dir, "empty_fee.csv"),
            output_dir=self.output_dir
        )
        
        minimal_converter = CSVToXMLConverter(minimal_config, self.logger)
        
        # Should complete without error
        minimal_converter.convert()
        
        # Should create XML file
        output_files = list(Path(self.output_dir).glob("*.xml"))
        self.assertEqual(len(output_files), 1)
        
        # XML should still have basic structure
        xml_file = output_files[0]
        tree = ET.parse(xml_file)
        root = tree.getroot()
        
        self.assertEqual(root.tag, "trade")
        
        # Should have empty or minimal sections
        cashflows = root.find("cashflows")
        self.assertIsNotNone(cashflows)
    
    def test_large_dataset_performance(self):
        """Test performance with larger dataset"""
        # Create larger test dataset
        large_trade_file = os.path.join(self.temp_dir, "large_trade.csv")
        
        with open(large_trade_file, 'w') as f:
            f.write("ticketNo,refNo,tradeType,amount\n")
            for i in range(100):  # 100 trades
                f.write(f"T{i:03d},REF{i:03d},BUY,{1000000 + i}\n")
        
        # Create corresponding large principle data
        large_principle_file = os.path.join(self.temp_dir, "large_principle.csv")
        with open(large_principle_file, 'w') as f:
            f.write("refNo,amount,date\n")
            for i in range(100):
                f.write(f"REF{i:03d},{100000 + i},2025-01-01\n")
        
        # Use minimal other files
        for filename in ["interestRate.csv", "interestPayment.csv", "amortization.csv", 
                        "calendar.csv", "fee.csv"]:
            filepath = os.path.join(self.temp_dir, f"large_{filename}")
            with open(filepath, 'w') as f:
                f.write("refNo\nREF001\n")  # Header with one data row
        
        # Create config
        large_config = Config(
            trade_file=large_trade_file,
            principle_file=large_principle_file,
            interest_rate_file=os.path.join(self.temp_dir, "large_interestRate.csv"),
            interest_payment_file=os.path.join(self.temp_dir, "large_interestPayment.csv"),
            amortization_file=os.path.join(self.temp_dir, "large_amortization.csv"),
            calendar_file=os.path.join(self.temp_dir, "large_calendar.csv"),
            fee_file=os.path.join(self.temp_dir, "large_fee.csv"),
            output_dir=self.output_dir
        )
        
        large_converter = CSVToXMLConverter(large_config, self.logger)
        
        # Run conversion and measure basic success
        import time
        start_time = time.time()
        large_converter.convert()
        end_time = time.time()
        
        # Should complete in reasonable time (less than 10 seconds for 100 records)
        conversion_time = end_time - start_time
        self.assertLess(conversion_time, 10.0)
        
        # Should create 100 XML files
        output_files = list(Path(self.output_dir).glob("*.xml"))
        self.assertEqual(len(output_files), 100)

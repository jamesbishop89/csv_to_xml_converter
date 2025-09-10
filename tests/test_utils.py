"""
Test utilities and fixtures
"""

import tempfile
import os
import pandas as pd
from pathlib import Path


class TestFixtures:
    """Common test fixtures for all tests"""
    
    @staticmethod
    def create_sample_csv_files(base_dir):
        """Create complete set of sample CSV files with camelCase headers"""
        files = {}
        
        # Trade file
        trade_file = os.path.join(base_dir, "trade.csv")
        with open(trade_file, 'w') as f:
            f.write("ticketNo,refNo,tradeType,amount\n")
            f.write("T001,REF001,BUY,1000000\n")
            f.write("T002,REF002,SELL,2000000\n")
            f.write("T003,REF003,BUY,1500000\n")
        files['trade'] = trade_file
        
        # Principle file
        principle_file = os.path.join(base_dir, "principle.csv")
        with open(principle_file, 'w') as f:
            f.write("refNo,amount,date\n")
            f.write("REF001,100000,2025-01-01\n")
            f.write("REF001,200000,2025-02-01\n")
            f.write("REF002,150000,2025-01-15\n")
            f.write("REF003,300000,2025-03-01\n")
        files['principle'] = principle_file
        
        # Interest rate file
        interest_rate_file = os.path.join(base_dir, "interestRate.csv")
        with open(interest_rate_file, 'w') as f:
            f.write("refNo,rate,effectiveDate\n")
            f.write("REF001,5.25,2025-01-01\n")
            f.write("REF001,5.50,2025-06-01\n")
            f.write("REF002,4.75,2025-01-15\n")
            f.write("REF003,6.00,2025-03-01\n")
        files['interest_rate'] = interest_rate_file
        
        # Interest payment file
        interest_payment_file = os.path.join(base_dir, "interestPayment.csv")
        with open(interest_payment_file, 'w') as f:
            f.write("refNo,paymentAmount,paymentDate\n")
            f.write("REF001,2625.00,2025-01-31\n")
            f.write("REF001,2750.00,2025-07-31\n")
            f.write("REF002,1425.00,2025-02-15\n")
            f.write("REF003,4500.00,2025-03-31\n")
        files['interest_payment'] = interest_payment_file
        
        # Amortization file
        amortization_file = os.path.join(base_dir, "amortization.csv")
        with open(amortization_file, 'w') as f:
            f.write("refNo,amortAmount,amortDate\n")
            f.write("REF001,25000.00,2025-03-01\n")
            f.write("REF001,25000.00,2025-09-01\n")
            f.write("REF002,37500.00,2025-04-15\n")
            f.write("REF003,50000.00,2025-06-01\n")
        files['amortization'] = amortization_file
        
        # Calendar file
        calendar_file = os.path.join(base_dir, "calendar.csv")
        with open(calendar_file, 'w') as f:
            f.write("refNo,calendarType,holidayDate,description\n")
            f.write("REF001,BUSINESS,2025-01-01,New Year\n")
            f.write("REF001,BUSINESS,2025-07-04,Independence Day\n")
            f.write("REF002,SETTLEMENT,2025-01-15,MLK Day\n")
            f.write("REF003,PAYMENT,2025-03-01,Weekend\n")
        files['calendar'] = calendar_file
        
        # Fee file
        fee_file = os.path.join(base_dir, "fee.csv")
        with open(fee_file, 'w') as f:
            f.write("refNo,feeType,feeAmount,feeDate\n")
            f.write("REF001,MANAGEMENT,500.00,2025-01-01\n")
            f.write("REF001,PROCESSING,100.00,2025-01-01\n")
            f.write("REF002,MANAGEMENT,750.00,2025-01-15\n")
            f.write("REF003,PROCESSING,150.00,2025-03-01\n")
            f.write("REF003,SETTLEMENT,200.00,2025-03-01\n")
        files['fee'] = fee_file
        
        return files
    
    @staticmethod
    def create_sample_dataframes():
        """Create sample dataframes for testing processors"""
        dataframes = {}
        
        # Trade dataframe
        dataframes['trade'] = pd.DataFrame({
            'refNo': ['REF001', 'REF002', 'REF003'],
            'refNo': ['REF001', 'REF002', 'REF003'],
            'tradeType': ['BUY', 'SELL', 'BUY'],
            'amount': ['1000000', '2000000', '1500000']
        })
        
        # Principle dataframe
        dataframes['principle'] = pd.DataFrame({
            'refNo': ['REF001', 'REF001', 'REF002', 'REF003'],
            'amount': ['100000', '200000', '150000', '300000'],
            'date': ['2025-01-01', '2025-02-01', '2025-01-15', '2025-03-01']
        })
        
        # Interest rate dataframe
        dataframes['interest_rate'] = pd.DataFrame({
            'refNo': ['REF001', 'REF001', 'REF002', 'REF003'],
            'rate': ['5.25', '5.50', '4.75', '6.00'],
            'effectiveDate': ['2025-01-01', '2025-06-01', '2025-01-15', '2025-03-01']
        })
        
        # Interest payment dataframe
        dataframes['interest_payment'] = pd.DataFrame({
            'refNo': ['REF001', 'REF001', 'REF002', 'REF003'],
            'paymentAmount': ['2625.00', '2750.00', '1425.00', '4500.00'],
            'paymentDate': ['2025-01-31', '2025-07-31', '2025-02-15', '2025-03-31']
        })
        
        # Amortization dataframe
        dataframes['amortization'] = pd.DataFrame({
            'refNo': ['REF001', 'REF001', 'REF002', 'REF003'],
            'amortAmount': ['25000.00', '25000.00', '37500.00', '50000.00'],
            'amortDate': ['2025-03-01', '2025-09-01', '2025-04-15', '2025-06-01']
        })
        
        # Calendar dataframe
        dataframes['calendar'] = pd.DataFrame({
            'refNo': ['REF001', 'REF001', 'REF002', 'REF003'],
            'calendarType': ['BUSINESS', 'BUSINESS', 'SETTLEMENT', 'PAYMENT'],
            'holidayDate': ['2025-01-01', '2025-07-04', '2025-01-15', '2025-03-01'],
            'description': ['New Year', 'Independence Day', 'MLK Day', 'Weekend']
        })
        
        # Fee dataframe
        dataframes['fee'] = pd.DataFrame({
            'refNo': ['REF001', 'REF001', 'REF002', 'REF003', 'REF003'],
            'feeType': ['MANAGEMENT', 'PROCESSING', 'MANAGEMENT', 'PROCESSING', 'SETTLEMENT'],
            'feeAmount': ['500.00', '100.00', '750.00', '150.00', '200.00'],
            'feeDate': ['2025-01-01', '2025-01-01', '2025-01-15', '2025-03-01', '2025-03-01']
        })
        
        return dataframes


class MockLogger:
    """Mock logger for testing"""
    
    def __init__(self):
        self.debug_calls = []
        self.info_calls = []
        self.warning_calls = []
        self.error_calls = []
    
    def debug(self, msg, *args, **kwargs):
        self.debug_calls.append(msg)
    
    def info(self, msg, *args, **kwargs):
        self.info_calls.append(msg)
    
    def warning(self, msg, *args, **kwargs):
        self.warning_calls.append(msg)
    
    def error(self, msg, *args, **kwargs):
        self.error_calls.append(msg)
    
    def reset(self):
        """Reset all call logs"""
        self.debug_calls.clear()
        self.info_calls.clear()
        self.warning_calls.clear()
        self.error_calls.clear()

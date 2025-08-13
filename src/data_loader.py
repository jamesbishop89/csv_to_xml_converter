"""
Data loading functionality for CSV files.
"""

import logging
import pandas as pd
from typing import Dict

from .config import Config, CSVToXMLConverterError


class DataFrameLoader:
    """Handles loading and validation of CSV files"""
    
    def __init__(self, logger: logging.Logger):
        self.logger = logger
    
    def load_csv(self, file_path: str, file_type: str):
        """Load a single CSV file with error handling"""
        try:
            self.logger.info(f"Loading {file_type} file: {file_path}")
            df = pd.read_csv(file_path)
            self.logger.debug(f"Loaded {len(df)} records from {file_type} file")
            return df
        except Exception as e:
            raise CSVToXMLConverterError(f"Error loading {file_type} file '{file_path}': {e}")
    
    def load_all_files(self, config: Config):
        """Load all CSV files"""
        self.logger.info("Loading all CSV files...")
        
        file_mappings = {
            'trade': config.trade_file,
            'principle': config.principle_file,
            'interest_rate': config.interest_rate_file,
            'interest_payment': config.interest_payment_file,
            'amortization': config.amortization_file,
            'calendar': config.calendar_file
        }
        
        dataframes = {}
        for file_type, file_path in file_mappings.items():
            dataframes[file_type] = self.load_csv(file_path, file_type)
        
        self.logger.info("All CSV files loaded successfully")
        return dataframes

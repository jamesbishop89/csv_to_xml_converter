"""
Data loading functionality for CSV files.
"""

import logging
import pandas as pd
from typing import Dict, Any

from .config import Config, CSVToXMLConverterError


class DataLoader:
    """Handles loading CSV data files"""
    
    def __init__(self, config: Config, logger: logging.Logger):
        self.config = config
        self.logger = logger
    
    def load_data(self) -> Dict[str, pd.DataFrame]:
        """
        Load all CSV files specified in the configuration
        
        Returns:
            Dictionary mapping file types to their DataFrames
        """
        try:
            self.logger.info("Loading data files...")
            
            # Map file types to their paths
            file_mappings = {
                'trade': self.config.trade_file,
                'principle': self.config.principle_file,
                'interest_rate': self.config.interest_rate_file,
                'interest_payment': self.config.interest_payment_file,
                'amortization': self.config.amortization_file,
                'calendar': self.config.calendar_file,
                'fee': self.config.fee_file
            }
            
            data = {}
            
            # Load each file
            for file_type, file_path in file_mappings.items():
                try:
                    self.logger.info(f"Loading {file_type} data from {file_path}")
                    df = pd.read_csv(file_path)
                    data[file_type] = df
                    self.logger.info(f"Loaded {len(df)} records from {file_type}")
                    
                except Exception as e:
                    self.logger.error(f"Error loading {file_type} file '{file_path}': {e}")
                    raise CSVToXMLConverterError(f"Failed to load {file_type} file: {e}")
            
            return data
            
        except Exception as e:
            self.logger.error(f"Error loading data: {e}")
            raise CSVToXMLConverterError(f"Data loading failed: {e}")

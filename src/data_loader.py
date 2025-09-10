"""
CSV data loading functionality for the converter.

This module handles loading and validation of all CSV input files required
for the conversion process, with optimized pandas settings for production use.
"""

import logging
import pandas as pd
from typing import Dict, Any

from .config import Config, CSVToXMLConverterError


class DataLoader:
    """
    Handles loading and validation of CSV data files for the conversion process.
    
    This class is responsible for reading all required CSV files specified in the
    configuration, validating their content, and returning them as pandas DataFrames
    optimized for string operations and memory efficiency.
    
    Attributes:
        config: Configuration object containing file paths and settings
        logger: Logger instance for tracking loading progress and errors
    """
    
    def __init__(self, config: Config, logger: logging.Logger):
        """
        Initialize the data loader with configuration and logging.
        
        Args:
            config: Configuration object with file paths
            logger: Logger for tracking operations
        """
        self.config = config
        self.logger = logger
    
    def load_data(self) -> Dict[str, pd.DataFrame]:
        """
        Load all CSV files specified in the configuration into pandas DataFrames.
        
        Loads all required CSV files with production-optimized pandas settings:
        - dtype=str to ensure all data is treated as strings
        - na_filter=False to preserve empty cells as empty strings
        - keep_default_na=False to prevent pandas from converting values to NaN
        
        Returns:
            Dictionary mapping file type names to their corresponding DataFrames.
            Keys: 'trade', 'principle', 'interest_rate', 'interest_payment', 
                  'amortization', 'calendar', 'fee'
        
        Raises:
            CSVToXMLConverterError: If any file cannot be loaded or is invalid
        """
        try:
            self.logger.info("Starting CSV data loading process...")
            
            # Define mapping of logical file types to their actual file paths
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
            
            # Load each CSV file with production-optimized pandas settings
            for file_type, file_path in file_mappings.items():
                try:
                    self.logger.info(f"Loading {file_type} data from {file_path}")
                    
                    # Load CSV with memory-efficient, string-focused settings for production
                    df = pd.read_csv(
                        file_path,
                        dtype=str,              # Read all columns as strings to prevent type conversion issues
                        na_filter=False,        # Don't convert empty cells to NaN values
                        keep_default_na=False   # Preserve empty strings instead of converting to NaN
                    )
                    
                    # Validate that the file contains actual data
                    if df.empty:
                        raise CSVToXMLConverterError(f"{file_type} file '{file_path}' contains no data")
                    
                    data[file_type] = df
                    self.logger.info(f"Successfully loaded {len(df)} records from {file_type} file")
                    
                except pd.errors.EmptyDataError:
                    # Handle completely empty CSV files
                    self.logger.error(f"Empty data file: {file_path}")
                    raise CSVToXMLConverterError(f"Empty {file_type} file: {file_path}")
                    
                except pd.errors.ParserError as e:
                    # Handle malformed CSV files
                    self.logger.error(f"CSV parsing error in {file_path}: {e}")
                    raise CSVToXMLConverterError(f"Invalid CSV format in {file_type} file: {e}")
                    
                except Exception as e:
                    # Handle any other file loading errors
                    self.logger.error(f"Error loading {file_type} file '{file_path}': {e}")
                    raise CSVToXMLConverterError(f"Failed to load {file_type} file: {e}")
            
            self.logger.info(f"Successfully loaded all {len(data)} data files")
            return data
            
        except Exception as e:
            self.logger.error(f"Critical error during data loading: {e}")
            raise CSVToXMLConverterError(f"Data loading failed: {e}")

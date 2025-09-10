"""
Fee Processor Module

This module provides functionality for processing fee data from CSV files.
It handles validation, filtering, and retrieval of fee records based on reference numbers.
"""

import logging
import pandas as pd
from typing import List, Dict, Any

from .config import CSVToXMLConverterError


class FeeProcessor:
    """
    Processes fee data and provides methods to retrieve fee records by reference number.
    
    This class handles the validation and processing of fee data loaded from CSV files.
    It ensures data integrity and provides efficient access to fee records using
    vectorized pandas operations for optimal performance.
    """
    
    def __init__(self, fee_df: pd.DataFrame, logger: logging.Logger):
        """
        Initialize the FeeProcessor with fee data and logger.
        
        Args:
            fee_df: DataFrame containing fee data with required 'refNo' column
            logger: Logger instance for tracking operations and errors
            
        Raises:
            CSVToXMLConverterError: If required columns are missing from fee data
        """
        self.fee_df = fee_df
        self.logger = logger
        self._validate_fee_data()
    
    def _validate_fee_data(self):
        """
        Validate that the fee DataFrame contains all required columns.
        
        Ensures the fee data has the necessary 'refNo' column for processing.
        Logs validation results and raises error if validation fails.
        
        Raises:
            CSVToXMLConverterError: If required columns are missing
        """
        required_columns = ['refNo']
        missing_columns = [col for col in required_columns if col not in self.fee_df.columns]
        
        if missing_columns:
            error_msg = f"Fee data is missing required columns: {missing_columns}"
            self.logger.error(error_msg)
            raise CSVToXMLConverterError(error_msg)
        
        self.logger.info(f"Fee data validation passed. Found {len(self.fee_df)} fee records")
    
    def get_fee_records(self, ref_no: str) -> List[Dict[str, Any]]:
        """
        Retrieve all fee records matching the specified reference number.
        
        Uses vectorized pandas operations for efficient filtering of fee data.
        Returns empty list if no matching records found or if errors occur.
        
        Args:
            ref_no: The reference number to search for in the fee data
            
        Returns:
            List of dictionaries containing fee record data for the reference number.
            Each dictionary represents one fee record with all available columns.
            Returns empty list if no matches found.
            
        Example:
            >>> processor.get_fee_records("REF123")
            [{'refNo': 'REF123', 'amount': '100.00', 'type': 'service_fee'}]
        """
        try:
            # Production optimization: use vectorized comparison without type conversion
            # Since data loader reads as strings, no need for astype conversion
            matching_records = self.fee_df[self.fee_df['refNo'] == ref_no]
            
            if matching_records.empty:
                self.logger.debug(f"No fee records found for refNo={ref_no}")
                return []
            
            # Convert to list of dictionaries
            fee_records = matching_records.to_dict('records')
            self.logger.debug(f"Found {len(fee_records)} fee records for refNo={ref_no}")
            
            return fee_records
            
        except KeyError:
            self.logger.error(f"refNo column not found in fee data")
            return []
        except Exception as e:
            self.logger.error(f"Error retrieving fee records for refNo={ref_no}: {e}")
            return []

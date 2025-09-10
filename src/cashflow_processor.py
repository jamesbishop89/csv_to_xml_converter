"""
Cashflow data processing functionality for financial transactions.

This module handles the processing of various types of cashflow data including
principle payments, interest rates, interest payments, and amortization schedules.
All data is linked by reference number (refNo) for trade aggregation.
"""

import logging
import pandas as pd
from typing import Dict, List

from .config import CSVToXMLConverterError


class CashflowProcessor:
    """
    Processes and retrieves cashflow data linked to specific trade references.
    
    This class handles four types of cashflow data:
    - Principle payments and flows
    - Interest rate schedules
    - Interest payment records  
    - Amortization schedules
    
    All cashflow records are filtered and retrieved based on the reference number
    (refNo) that links them to specific trades.
    
    Attributes:
        dataframes: Dictionary containing pandas DataFrames for each cashflow type
        logger: Logger instance for tracking processing operations and errors
    """
    
    def __init__(self, dataframes: Dict[str, pd.DataFrame], logger: logging.Logger):
        """
        Initialize the cashflow processor with data and logging.
        
        Args:
            dataframes: Dictionary mapping cashflow types to their DataFrames.
                       Expected keys: 'principle', 'interest_rate', 'interest_payment', 'amortization'
            logger: Logger for tracking operations and errors
        """
        self.dataframes = dataframes
        self.logger = logger
    
    def get_cashflow_records(self, ref_no: str) -> Dict[str, List[Dict]]:
        """
        Retrieve all cashflow records associated with a specific reference number.
        
        Searches through all cashflow types and returns matching records for the
        given reference number. Each cashflow type is processed independently
        to ensure data integrity and error isolation.
        
        Args:
            ref_no: Reference number to search for across all cashflow types
            
        Returns:
            Dictionary containing lists of matching records for each cashflow type.
            Structure: {
                'principle': [list of principle records],
                'interest_rate': [list of interest rate records], 
                'interest_payment': [list of interest payment records],
                'amortization': [list of amortization records]
            }
        """
        # Initialize empty result structure for all cashflow types
        cashflows = {
            'principle': [],
            'interest_rate': [],
            'interest_payment': [],
            'amortization': []
        }
        
        # Process each cashflow type independently using vectorized operations
        for cashflow_type in cashflows.keys():
            df = self.dataframes.get(cashflow_type)
            
            # Validate that the dataframe exists and has required columns
            if df is None:
                self.logger.warning(f"No dataframe found for cashflow type: {cashflow_type}")
                continue
                
            if 'refNo' not in df.columns:
                self.logger.warning(f"No refNo column found in {cashflow_type} dataframe")
                continue
                
            # Use efficient vectorized pandas operations for filtering
            try:
                # Create boolean mask for matching reference numbers
                mask = df['refNo'] == ref_no
                records = df[mask]
                
                if not records.empty:
                    # Convert matching records to list of dictionaries
                    cashflows[cashflow_type] = records.to_dict('records')
                    self.logger.debug(f"Found {len(records)} {cashflow_type} record(s) for refNo={ref_no}")
                else:
                    self.logger.debug(f"No {cashflow_type} records found for refNo={ref_no}")
                    
            except Exception as e:
                self.logger.error(f"Error filtering {cashflow_type} records for refNo {ref_no}: {e}")
                # Continue processing other cashflow types to maximize data recovery
        
        return cashflows

"""
Cashflow data processing functionality.
"""

import logging
import pandas as pd
from typing import Dict, List

from .config import CSVToXMLConverterError


class CashflowProcessor:
    """Handles cashflow record processing"""
    
    def __init__(self, dataframes, logger: logging.Logger):
        self.dataframes = dataframes
        self.logger = logger
    
    def get_cashflow_records(self, ticket_no: str, ref_no: str):
        """
        Get cashflow records for a specific TICKETNO and REFNO combination
        
        Args:
            ticket_no: TICKETNO value
            ref_no: REFNO value
            
        Returns:
            Dictionary containing lists of records for each cashflow type
        """
        cashflows = {
            'principle': [],
            'interest_rate': [],
            'interest_payment': [],
            'amortization': []
        }
        
        # Filter records based on TICKETNO and REFNO
        for cashflow_type in cashflows.keys():
            df = self.dataframes.get(cashflow_type)
            if df is None:
                self.logger.warning(f"No dataframe found for cashflow type: {cashflow_type}")
                continue
                
            if 'TICKETNO' in df.columns and 'REFNO' in df.columns:
                records = df[
                    (df['TICKETNO'] == ticket_no) & 
                    (df['REFNO'] == ref_no)
                ]
                cashflows[cashflow_type] = records.to_dict('records')
                self.logger.debug(f"Found {len(records)} {cashflow_type} record(s) for {ticket_no}/{ref_no}")
            else:
                self.logger.warning(f"Missing required columns (TICKETNO, REFNO) in {cashflow_type} dataframe")
        
        return cashflows

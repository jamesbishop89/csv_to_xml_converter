"""
Fee processing functionality.
"""

import logging
import pandas as pd
from typing import List, Dict, Any

from .config import CSVToXMLConverterError


class FeeProcessor:
    """Handles fee data processing and linking"""
    
    def __init__(self, fee_df: pd.DataFrame, logger: logging.Logger):
        self.fee_df = fee_df
        self.logger = logger
        self._validate_fee_data()
    
    def _validate_fee_data(self):
        """Validate the fee dataframe has required columns"""
        required_columns = ['refNo']
        missing_columns = [col for col in required_columns if col not in self.fee_df.columns]
        
        if missing_columns:
            error_msg = f"Fee data is missing required columns: {missing_columns}"
            self.logger.error(error_msg)
            raise CSVToXMLConverterError(error_msg)
        
        self.logger.info(f"Fee data validation passed. Found {len(self.fee_df)} fee records")
    
    def get_fee_records(self, ref_no: str) -> List[Dict[str, Any]]:
        """
        Get fee records for a specific reference number
        
        Args:
            ref_no: The reference number to match
            
        Returns:
            List of fee record dictionaries
        """
        try:
            # Filter records matching refNo only
            matching_records = self.fee_df[
                self.fee_df['refNo'].astype(str) == str(ref_no)
            ]
            
            if matching_records.empty:
                self.logger.debug(f"No fee records found for refNo={ref_no}")
                return []
            
            # Convert to list of dictionaries
            fee_records = matching_records.to_dict('records')
            self.logger.debug(f"Found {len(fee_records)} fee records for refNo={ref_no}")
            
            return fee_records
            
        except Exception as e:
            self.logger.error(f"Error retrieving fee records for refNo={ref_no}: {e}")
            return []

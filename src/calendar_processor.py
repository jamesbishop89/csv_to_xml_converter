"""
Calendar data processing functionality.
"""

import logging
import pandas as pd
from typing import Dict, List

from .config import CSVToXMLConverterError


class CalendarProcessor:
    """Handles calendar record processing"""
    
    def __init__(self, calendar_df, logger: logging.Logger):
        self.calendar_df = calendar_df
        self.logger = logger
    
    def get_calendar_records(self, ref_no: str):
        """
        Get calendar records for a specific REFNO
        
        Args:
            ref_no: REFNO value to match with concatenated REFER_CODE + REFER_NO in calendar file
            
        Returns:
            List of calendar records
        """
        try:
            # Create a copy of the calendar dataframe to avoid modifying the original
            calendar_df_copy = self.calendar_df.copy()
            
            # Validate required columns
            required_columns = ['REFER_CODE', 'REFER_NO']
            missing_columns = [col for col in required_columns if col not in calendar_df_copy.columns]
            if missing_columns:
                self.logger.error(f"Missing required columns in calendar file: {missing_columns}")
                return []
            
            # Create concatenated field for matching (REFER_CODE + REFER_NO = REFNO)
            # Format REFER_NO to preserve leading zeros if needed
            calendar_df_copy['CONCATENATED_REF'] = (
                calendar_df_copy['REFER_CODE'].astype(str) + 
                calendar_df_copy['REFER_NO'].astype(str).str.zfill(3)
            )
            
            calendar_records = calendar_df_copy[calendar_df_copy['CONCATENATED_REF'] == ref_no]
            self.logger.debug(f"Found {len(calendar_records)} calendar record(s) for ref_no: {ref_no}")
            
            # Remove the temporary concatenated column from the records before returning
            records = calendar_records.to_dict('records')
            for record in records:
                record.pop('CONCATENATED_REF', None)
            
            return records
            
        except Exception as e:
            self.logger.error(f"Error processing calendar records for {ref_no}: {e}")
            return []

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
        Get calendar records for a specific refNo
        
        Args:
            ref_no: refNo value to match
            
        Returns:
            List of calendar records
        """
        try:
            # Validate required column
            if 'refNo' not in self.calendar_df.columns:
                self.logger.error("Missing required column 'refNo' in calendar file")
                return []
            
            # Filter records matching refNo
            calendar_records = self.calendar_df[self.calendar_df['refNo'] == ref_no]
            self.logger.debug(f"Found {len(calendar_records)} calendar record(s) for refNo: {ref_no}")
            
            return calendar_records.to_dict('records')
            
        except Exception as e:
            self.logger.error(f"Error processing calendar records for refNo {ref_no}: {e}")
            return []

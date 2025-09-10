"""
Business calendar data processing for trade settlement and payment scheduling.

This module handles business calendar data that affects trade settlement dates,
payment schedules, and other time-sensitive financial operations. Calendar
records are linked to trades via reference number (refNo).
"""

import logging
import pandas as pd
from typing import Dict, List

from .config import CSVToXMLConverterError


class CalendarProcessor:
    """
    Processes business calendar data for trade-related date calculations.
    
    This class handles calendar data that includes holidays, business days,
    settlement rules, and other date-related information that affects 
    financial transaction processing and scheduling.
    
    All calendar records are linked to specific trades through the reference
    number (refNo) system for proper trade aggregation.
    
    Attributes:
        calendar_df: pandas DataFrame containing calendar data with business rules
        logger: Logger instance for tracking processing operations and errors
    """
    
    def __init__(self, calendar_df, logger: logging.Logger):
        """
        Initialize the calendar processor with calendar data and logging.
        
        Args:
            calendar_df: DataFrame containing calendar data with columns including refNo
            logger: Logger for tracking operations and errors
        """
        self.calendar_df = calendar_df
        self.logger = logger
    
    def get_calendar_records(self, ref_no: str):
        """
        Retrieve all calendar records associated with a specific reference number.
        
        Searches the calendar data for all records matching the given reference
        number. This includes business day rules, holidays, settlement dates,
        and other calendar-related information for the trade.
        
        Args:
            ref_no: Reference number to search for in calendar data
            
        Returns:
            List of dictionaries containing matching calendar records.
            Each dictionary represents one calendar rule or date entry.
            Returns empty list if no matches found or if errors occur.
        """
        try:
            # Validate that calendar dataframe exists and has required columns
            if self.calendar_df is None or self.calendar_df.empty:
                self.logger.warning("Calendar dataframe is None or empty")
                return []
                
            if 'refNo' not in self.calendar_df.columns:
                self.logger.error("Missing required column 'refNo' in calendar file")
                return []
            
            # Use efficient vectorized pandas operations for filtering
            calendar_records = self.calendar_df[self.calendar_df['refNo'] == ref_no]
            self.logger.debug(f"Found {len(calendar_records)} calendar record(s) for refNo: {ref_no}")
            
            # Convert matching records to list of dictionaries for easy XML processing
            return calendar_records.to_dict('records')
            
        except KeyError:
            self.logger.error("refNo column not found in calendar data")
            return []
        except Exception as e:
            self.logger.error(f"Error processing calendar records for refNo {ref_no}: {e}")
            return []

"""
Configuration management for CSV to XML converter.

This module handles all configuration settings including file paths, validation,
and error handling for the conversion process.
"""

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Union


class LogLevel(Enum):
    """Enumeration of available logging levels for the converter."""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"


class CSVToXMLConverterError(Exception):
    """Custom exception for converter-specific errors and validation failures."""
    pass


@dataclass
class Config:
    """
    Configuration class that stores and validates all file paths and settings.
    
    This class holds paths to all required CSV input files and the output directory.
    It automatically validates that all files exist and are readable during initialization.
    
    Attributes:
        trade_file: Path to the main trade data CSV file containing trade records
        principle_file: Path to principle payment data CSV file
        interest_rate_file: Path to interest rate data CSV file
        interest_payment_file: Path to interest payment data CSV file
        amortization_file: Path to amortization schedule CSV file
        calendar_file: Path to business calendar data CSV file
        fee_file: Path to fee data CSV file
        output_dir: Directory where generated XML files will be saved
        log_level: Logging level for the conversion process
    """
    trade_file: str
    principle_file: str
    interest_rate_file: str
    interest_payment_file: str
    amortization_file: str
    calendar_file: str
    fee_file: str
    output_dir: str = "output"
    log_level: LogLevel = LogLevel.INFO
    
    def __post_init__(self):
        """
        Validates configuration after object creation.
        
        Ensures all input files exist and are readable immediately upon object creation
        to catch configuration errors early in the process.
        
        Raises:
            CSVToXMLConverterError: If any validation check fails
        """
        try:
            self.validate()
        except FileNotFoundError as e:
            raise CSVToXMLConverterError(f"Configuration validation failed: {e}")
    
    def validate(self) -> None:
        """
        Performs comprehensive validation of all configuration settings.
        
        Validates that:
        - All required CSV input files exist and are accessible
        - All files are actual files (not directories or special files)
        - All files contain data (are not empty)
        
        Raises:
            FileNotFoundError: If any required file is missing or inaccessible
            CSVToXMLConverterError: If any file is empty or invalid
        """
        # List of all required input files and their descriptive names
        files = [
            self.trade_file, self.principle_file, self.interest_rate_file,
            self.interest_payment_file, self.amortization_file, self.calendar_file, self.fee_file
        ]
        file_names = ["trade", "principle", "interest_rate", "interest_payment", "amortization", "calendar", "fee"]
        
        # Validate each file individually with descriptive error messages
        for file_path, file_name in zip(files, file_names):
            file_obj = Path(file_path)
            
            if not file_obj.exists():
                raise FileNotFoundError(f"{file_name} file '{file_path}' does not exist.")
                
            if not file_obj.is_file():
                raise FileNotFoundError(f"{file_name} path '{file_path}' is not a valid file.")
                
            if file_obj.stat().st_size == 0:
                raise CSVToXMLConverterError(f"{file_name} file '{file_path}' is empty.")

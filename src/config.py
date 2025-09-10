"""
Configuration and common types for the CSV to XML converter.
"""

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Union


class LogLevel(Enum):
    """Logging levels"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"


@dataclass
class Config:
    """Configuration class for the converter"""
    trade_file: str
    principle_file: str
    interest_rate_file: str
    interest_payment_file: str
    amortization_file: str
    calendar_file: str
    fee_file: str
    output_dir: str = "output"
    log_level: LogLevel = LogLevel.INFO
    
    def validate(self) -> None:
        """Validate configuration"""
        files = [
            self.trade_file, self.principle_file, self.interest_rate_file,
            self.interest_payment_file, self.amortization_file, self.calendar_file, self.fee_file
        ]
        file_names = ["trade", "principle", "interest_rate", "interest_payment", "amortization", "calendar", "fee"]
        
        for file_path, file_name in zip(files, file_names):
            if not Path(file_path).exists():
                raise FileNotFoundError(f"{file_name} file '{file_path}' does not exist.")


class CSVToXMLConverterError(Exception):
    """Custom exception for converter errors"""
    pass

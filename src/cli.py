"""
Command Line Interface Module

This module provides the command-line interface for the CSV to XML converter.
It handles argument parsing, logging configuration, and orchestrates the
conversion process with proper error handling and user feedback.
"""

import argparse
import logging
import sys

from .config import Config, LogLevel, CSVToXMLConverterError
from .converter import CSVToXMLConverter


def setup_logging(log_level: LogLevel) -> logging.Logger:
    """
    Configure logging for the converter application.
    
    Sets up a console logger with appropriate formatting and level configuration.
    Prevents duplicate handlers when called multiple times in the same session.
    
    Args:
        log_level: The logging level to use (DEBUG, INFO, WARNING, ERROR)
        
    Returns:
        Configured logger instance for the converter application
    """
    logger = logging.getLogger('csv_to_xml_converter')
    
    # Prevent duplicate handlers in production
    if logger.handlers:
        logger.handlers.clear()
    
    logger.setLevel(getattr(logging, log_level.value))
    
    # Create console handler
    handler = logging.StreamHandler()
    handler.setLevel(getattr(logging, log_level.value))
    
    # Create formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    
    # Add handler to logger
    logger.addHandler(handler)
    
    return logger


def setup_argument_parser() -> argparse.ArgumentParser:
    """
    Create and configure the command-line argument parser.
    
    Defines all command-line arguments required for the CSV to XML conversion,
    including input file paths, output directory, and logging configuration.
    
    Returns:
        Configured ArgumentParser instance ready for parsing command-line arguments
        
    Arguments Configured:
        --trade: Path to the main trade CSV file (required)
        --principle: Path to the principle cashflow CSV file (required)
        --interest-rate: Path to the interest rate CSV file (required)
        --interest-payment: Path to the interest payment CSV file (required)
        --amortization: Path to the amortization CSV file (required)
        --calendar: Path to the calendar CSV file (required)
        --fee: Path to the fee CSV file (required)
        --output-dir: Output directory for XML files (default: 'output')
        --log-level: Logging verbosity level (default: 'INFO')
    """
    parser = argparse.ArgumentParser(
        description='Convert 7 CSV files to XML format with trade records and linked cashflows/calendars/fees'
    )
    
    parser.add_argument('--trade', '--trade-file', required=True, help='Path to the main trade CSV file')
    parser.add_argument('--principle', '--principle-file', required=True, help='Path to the principle CSV file')
    parser.add_argument('--interest-rate', '--interest-rate-file', required=True, help='Path to the interest rate CSV file')
    parser.add_argument('--interest-payment', '--interest-payment-file', required=True, help='Path to the interest payment CSV file')
    parser.add_argument('--amortization', '--amortization-file', required=True, help='Path to the amortization CSV file')
    parser.add_argument('--calendar', '--calendar-file', required=True, help='Path to the calendar CSV file')
    parser.add_argument('--fee', '--fee-file', required=True, help='Path to the fee CSV file')
    parser.add_argument('--output-dir', '-o', default='output', help='Output directory for generated XML files')
    parser.add_argument('--log-level', choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'], default='INFO', help='Logging level')
    
    return parser


def main():
    """
    Main entry point for the CSV to XML converter application.
    
    Handles the complete application lifecycle including:
    1. Command-line argument parsing and validation
    2. Configuration setup and validation
    3. Logging initialization
    4. Converter execution with error handling
    5. Graceful error reporting and exit codes
    
    Exit Codes:
        0: Successful conversion
        1: Conversion error, user interruption, or unexpected failure
    """
    try:
        parser = setup_argument_parser()
        args = parser.parse_args()
        
        config = Config(
            trade_file=args.trade,
            principle_file=args.principle,
            interest_rate_file=args.interest_rate,
            interest_payment_file=args.interest_payment,
            amortization_file=args.amortization,
            calendar_file=args.calendar,
            fee_file=args.fee,
            output_dir=args.output_dir,
            log_level=LogLevel(args.log_level)
        )
        
        # Validate configuration
        config.validate()
        
        # Setup logging
        logger = setup_logging(config.log_level)
        
        # Create and run converter
        converter = CSVToXMLConverter(config, logger)
        converter.convert()
        
    except KeyboardInterrupt:
        print("\nConversion interrupted by user")
        sys.exit(1)
    except CSVToXMLConverterError as e:
        print(f"Conversion error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

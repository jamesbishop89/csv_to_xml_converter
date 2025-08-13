"""
Command line interface for the CSV to XML converter.
"""

import argparse
import sys

from .config import Config, LogLevel, CSVToXMLConverterError
from .converter import CSVToXMLConverter


def setup_argument_parser() -> argparse.ArgumentParser:
    """Setup command line argument parser"""
    parser = argparse.ArgumentParser(
        description='Convert 6 CSV files to XML format with trade records and linked cashflows/calendars',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Example usage:
  python -m src.cli --trade trades.csv --principle principle.csv --interest-rate interest_rates.csv --interest-payment interest_payments.csv --amortization amortization.csv --calendar calendars.csv
        '''
    )
    
    # Add required arguments
    parser.add_argument('--trade', '--trade-file', 
                       required=True, 
                       help='Path to the main trade CSV file')
    
    parser.add_argument('--principle', '--principle-file', 
                       required=True, 
                       help='Path to the principle CSV file')
    
    parser.add_argument('--interest-rate', '--interest-rate-file', 
                       required=True, 
                       help='Path to the interest rate CSV file')
    
    parser.add_argument('--interest-payment', '--interest-payment-file', 
                       required=True, 
                       help='Path to the interest payment CSV file')
    
    parser.add_argument('--amortization', '--amortization-file', 
                       required=True, 
                       help='Path to the amortization CSV file')
    
    parser.add_argument('--calendar', '--calendar-file', 
                       required=True, 
                       help='Path to the calendar CSV file')
    
    parser.add_argument('--output-dir', '-o', 
                       default='output', 
                       help='Output directory for generated XML files (default: output)')
    
    parser.add_argument('--log-level', 
                       choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       default='INFO',
                       help='Logging level (default: INFO)')
    
    return parser


def main() -> None:
    """Main function to handle command line arguments and run conversion"""
    try:
        # Setup argument parser
        parser = setup_argument_parser()
        args = parser.parse_args()
        
        # Create configuration
        config = Config(
            trade_file=args.trade,
            principle_file=args.principle,
            interest_rate_file=args.interest_rate,
            interest_payment_file=args.interest_payment,
            amortization_file=args.amortization,
            calendar_file=args.calendar,
            output_dir=args.output_dir,
            log_level=LogLevel(args.log_level)
        )
        
        # Create and run converter
        converter = CSVToXMLConverter(config)
        converter.run()
        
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

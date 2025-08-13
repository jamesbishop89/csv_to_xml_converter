#!/usr/bin/env python3
"""
CSV to XML Converter Script - Main Entry Point

This script processes 6 CSV files and generates XML files for each trade record
that shares the same ID across the files.

This is the main entry point that maintains backward compatibility.
For modular usage, import from the src package directly.

Usage:
    python csv_to_xml_converter.py --trade <trade_file> --principle <principle_file> 
                                   --interest-rate <interest_rate_file> --interest-payment <interest_payment_file> 
                                   --amortization <amortization_file> --calendar <calendar_file>
                                   [--output-dir <output_directory>]

Example:
    python csv_to_xml_converter.py --trade trades.csv --principle principle.csv 
                                   --interest-rate interest_rates.csv --interest-payment interest_payments.csv 
                                   --amortization amortization.csv --calendar calendars.csv
"""

import sys
import os
from pathlib import Path

# Add the project root directory to Python path so we can import from src
project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

# Verify src directory exists
src_dir = project_root / "src"
if not src_dir.exists():
    print(f"Error: 'src' directory not found at {src_dir}")
    print(f"Make sure you're running this script from the project root directory.")
    print(f"Current working directory: {Path.cwd()}")
    print(f"Script location: {Path(__file__).resolve()}")
    sys.exit(1)

# Import the CLI module to maintain backward compatibility
from src.cli import main

if __name__ == "__main__":
    main()

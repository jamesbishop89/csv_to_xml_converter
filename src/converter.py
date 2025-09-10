"""
CSV to XML Converter Module

This module provides the main conversion functionality for transforming CSV data
into structured XML documents. It orchestrates data loading, processing, and
XML generation while handling errors and providing comprehensive logging.
"""

import logging
import pandas as pd
from pathlib import Path
from typing import Dict

from .config import Config, CSVToXMLConverterError
from .data_loader import DataLoader
from .cashflow_processor import CashflowProcessor
from .calendar_processor import CalendarProcessor
from .fee_processor import FeeProcessor
from .xml_generator import XMLGenerator


class CSVToXMLConverter:
    """
    Main converter class that orchestrates the CSV to XML conversion process.
    
    This class manages the entire conversion workflow from loading CSV data
    through generating XML output files. It coordinates multiple processor
    classes and handles error recovery to ensure robust operation even when
    individual records fail processing.
    """
    
    def __init__(self, config: Config, logger: logging.Logger):
        """
        Initialize the converter with configuration and logger.
        
        Args:
            config: Configuration object containing file paths and settings
            logger: Logger instance for tracking conversion operations
        """
        self.config = config
        self.logger = logger
    
    def convert(self) -> None:
        """
        Execute the complete CSV to XML conversion process.
        
        This method orchestrates the entire conversion workflow:
        1. Loads CSV data from configured file paths
        2. Validates data availability and integrity
        3. Initializes processing components for each data type
        4. Processes each trade record to generate XML output
        5. Saves individual XML files for each trade
        6. Provides comprehensive logging and error reporting
        
        The conversion is designed to be fault-tolerant, continuing to process
        remaining records even if individual trades fail conversion.
        
        Raises:
            CSVToXMLConverterError: If the conversion process fails or no trade data is available
            
        Output:
            Creates XML files in the configured output directory, one file per trade record.
            Each file is named using the format {ticketNo}_{refNo}.xml with fallbacks for missing values.
        """
        try:
            self.logger.info("Starting CSV to XML conversion...")
            
            # Load data
            data_loader = DataLoader(self.config, self.logger)
            data = data_loader.load_data()
            
            # Validate loaded data
            if not data or not data.get('trade') is not None or data['trade'].empty:
                raise CSVToXMLConverterError("No trade data available for conversion")
                
            # Initialize processors
            self.logger.info("Initializing processors...")
            
            # Production optimization: prepare cashflow dataframes efficiently  
            cashflow_dataframes = {
                'principle': data.get('principle'),
                'interest_rate': data.get('interest_rate'), 
                'interest_payment': data.get('interest_payment'),
                'amortization': data.get('amortization')
            }
            
            # Validate required data
            for key, df in cashflow_dataframes.items():
                if df is None or df.empty:
                    self.logger.warning(f"No {key} data available")
            
            cashflow_processor = CashflowProcessor(cashflow_dataframes, self.logger)
            calendar_processor = CalendarProcessor(data.get('calendar'), self.logger)
            fee_processor = FeeProcessor(data.get('fee'), self.logger)
            
            # Initialize XML generator
            xml_generator = XMLGenerator(self.logger)
            
            # Process each trade record
            self.logger.info("Processing trade records...")
            output_path = Path(self.config.output_dir)
            output_path.mkdir(parents=True, exist_ok=True)
            
            trade_data = data['trade']
            total_trades = len(trade_data)
            processed_count = 0
            error_count = 0
            
            for index, trade_record in trade_data.iterrows():
                try:
                    self.logger.debug(f"Processing trade {index + 1} of {total_trades}")
                    
                    # Production optimization: validate trade record
                    trade_dict = trade_record.to_dict()
                    if not trade_dict:
                        self.logger.warning(f"Empty trade record at index {index}")
                        continue
                    
                    # Create XML for this trade
                    trade_xml = xml_generator.create_trade_xml(
                        trade_dict,
                        cashflow_processor,
                        calendar_processor,
                        fee_processor
                    )
                    
                    # Generate filename using ticketNo_refNo format
                    ticket_no = trade_record.get('ticketNo', '').strip()
                    ref_no = trade_record.get('refNo', '').strip()
                    
                    # Handle missing ticketNo or refNo with fallbacks
                    if not ticket_no:
                        ticket_no = f"T{index:03d}"
                        self.logger.warning(f"No ticketNo found for trade at index {index}, using: {ticket_no}")
                    
                    if not ref_no:
                        ref_no = f"REF{index:03d}"
                        self.logger.warning(f"No refNo found for trade at index {index}, using: {ref_no}")
                    
                    filename = f"{ticket_no}_{ref_no}.xml"
                    filepath = output_path / filename
                    
                    # Production optimization: save XML with error handling
                    xml_string = xml_generator.prettify_xml(trade_xml)
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(xml_string)
                    
                    processed_count += 1
                    self.logger.debug(f"Generated XML file: {filepath}")
                    
                except Exception as e:
                    error_count += 1
                    self.logger.error(f"Error processing trade record {index}: {e}")
                    continue
            
            # Production optimization: comprehensive completion logging
            self.logger.info(f"Conversion completed. Processed: {processed_count}, Errors: {error_count}, Total: {total_trades}")
            self.logger.info(f"Output files in: {output_path}")
            
            if error_count > 0:
                self.logger.warning(f"Conversion completed with {error_count} errors")
            
        except Exception as e:
            self.logger.error(f"Conversion failed: {e}")
            raise CSVToXMLConverterError(f"CSV to XML conversion failed: {e}")

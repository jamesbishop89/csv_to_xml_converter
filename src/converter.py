"""
Main converter class that orchestrates the conversion process.
"""

import logging
from pathlib import Path
from typing import Dict, Optional, Any
import pandas as pd

from .config import Config, CSVToXMLConverterError
from .data_loader import DataFrameLoader
from .cashflow_processor import CashflowProcessor
from .calendar_processor import CalendarProcessor
from .xml_generator import XMLGenerator


class CSVToXMLConverter:
    """Main converter class that orchestrates the conversion process"""
    
    def __init__(self, config: Config):
        """
        Initialize the converter with configuration
        
        Args:
            config: Configuration object containing file paths and settings
        """
        self.config = config
        self.logger = self._setup_logger()
        self.dataframes = None  # Will be Dict[str, pd.DataFrame] when loaded
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logging configuration"""
        logger = logging.getLogger(__name__)
        logger.setLevel(getattr(logging, self.config.log_level.value))
        
        # Clear existing handlers
        logger.handlers.clear()
        
        # Create console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(getattr(logging, self.config.log_level.value))
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(formatter)
        
        logger.addHandler(console_handler)
        return logger
    
    def load_data(self) -> None:
        """Load all CSV files"""
        try:
            loader = DataFrameLoader(self.logger)
            self.dataframes = loader.load_all_files(self.config)
        except Exception as e:
            self.logger.error(f"Failed to load data: {e}")
            raise CSVToXMLConverterError(f"Data loading failed: {e}")
    
    def process_and_generate_xml(self) -> None:
        """Process all trade records and generate XML files"""
        if not self.dataframes:
            raise CSVToXMLConverterError("Data must be loaded before processing")
        
        try:
            # Create output directory
            output_path = Path(self.config.output_dir)
            output_path.mkdir(parents=True, exist_ok=True)
            
            # Initialize processors
            cashflow_processor = CashflowProcessor(self.dataframes, self.logger)
            calendar_processor = CalendarProcessor(self.dataframes['calendar'], self.logger)
            xml_generator = XMLGenerator(self.logger)
            
            trade_df = self.dataframes['trade']
            self.logger.info(f"Processing {len(trade_df)} trade records...")
            
            successful_conversions = 0
            failed_conversions = 0
            
            for index, trade_record in trade_df.iterrows():
                try:
                    # Create XML for this trade
                    trade_xml = xml_generator.create_trade_xml(
                        trade_record.to_dict(), cashflow_processor, calendar_processor
                    )
                    
                    # Generate filename
                    ticket_no = trade_record.get('TICKETNO', f'TICKET_{index}')
                    ref_no = trade_record.get('REFNO', f'REF_{index}')
                    filename = f"{ticket_no}_{ref_no}.xml"
                    filepath = output_path / filename
                    
                    # Write XML to file
                    xml_string = xml_generator.prettify_xml(trade_xml)
                    
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(xml_string)
                    
                    self.logger.info(f"Generated: {filename}")
                    successful_conversions += 1
                    
                except Exception as e:
                    self.logger.error(f"Error processing trade record {index}: {e}")
                    failed_conversions += 1
                    continue
            
            self.logger.info(f"Conversion completed: {successful_conversions} successful, {failed_conversions} failed")
            self.logger.info(f"XML files generated in '{self.config.output_dir}' directory")
            
        except Exception as e:
            self.logger.error(f"Processing failed: {e}")
            raise CSVToXMLConverterError(f"XML generation failed: {e}")
    
    def run(self) -> None:
        """Main execution method"""
        try:
            self.logger.info("Starting CSV to XML conversion...")
            
            # Validate configuration
            self.config.validate()
            
            # Load data
            self.load_data()
            
            # Process and generate XML
            self.process_and_generate_xml()
            
            self.logger.info("Conversion completed successfully!")
            
        except Exception as e:
            self.logger.error(f"Conversion failed: {e}")
            raise

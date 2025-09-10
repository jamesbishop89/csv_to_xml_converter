"""
Main CSV to XML converter functionality.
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
    """Main converter class"""
    
    def __init__(self, config: Config, logger: logging.Logger):
        self.config = config
        self.logger = logger
    
    def convert(self) -> None:
        """Convert CSV data to XML format"""
        try:
            self.logger.info("Starting CSV to XML conversion...")
            
            # Load data
            data_loader = DataLoader(self.config, self.logger)
            data = data_loader.load_data()
            
            # Initialize processors
            self.logger.info("Initializing processors...")
            
            # Prepare cashflow dataframes
            cashflow_dataframes = {
                'principle': data['principle'],
                'interest_rate': data['interest_rate'],
                'interest_payment': data['interest_payment'],
                'amortization': data['amortization']
            }
            
            cashflow_processor = CashflowProcessor(cashflow_dataframes, self.logger)
            calendar_processor = CalendarProcessor(data['calendar'], self.logger)
            fee_processor = FeeProcessor(data['fee'], self.logger)
            
            # Initialize XML generator
            xml_generator = XMLGenerator(self.logger)
            
            # Process each trade record
            self.logger.info("Processing trade records...")
            output_path = Path(self.config.output_dir)
            output_path.mkdir(exist_ok=True)
            
            trade_data = data['trade']
            total_trades = len(trade_data)
            
            for index, trade_record in trade_data.iterrows():
                try:
                    self.logger.info(f"Processing trade {index + 1} of {total_trades}")
                    
                    # Create XML for this trade
                    trade_xml = xml_generator.create_trade_xml(
                        trade_record.to_dict(),
                        cashflow_processor,
                        calendar_processor,
                        fee_processor
                    )
                    
                    # Generate filename
                    ticket_no = trade_record.get('TICKETNO', f'trade_{index}')
                    filename = f"{ticket_no}.xml"
                    filepath = output_path / filename
                    
                    # Save XML to file
                    xml_string = xml_generator.prettify_xml(trade_xml)
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(xml_string)
                    
                    self.logger.info(f"Generated XML file: {filepath}")
                    
                except Exception as e:
                    self.logger.error(f"Error processing trade record {index}: {e}")
                    continue
            
            self.logger.info(f"Conversion completed. Output files in: {output_path}")
            
        except Exception as e:
            self.logger.error(f"Conversion failed: {e}")
            raise CSVToXMLConverterError(f"CSV to XML conversion failed: {e}")

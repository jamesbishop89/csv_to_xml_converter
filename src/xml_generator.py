"""
XML Generator Module

This module provides functionality for generating XML output from processed CSV data.
It creates structured XML documents with trade information, cashflows, calendars, and fees.
Handles XML element creation, formatting, and error recovery during generation.
"""

import logging
import pandas as pd
import xml.etree.ElementTree as ET
from xml.dom import minidom
from typing import Dict, List, Optional

from .cashflow_processor import CashflowProcessor
from .calendar_processor import CalendarProcessor
from .config import CSVToXMLConverterError


class XMLGenerator:
    """
    Generates XML documents from processed CSV data.
    
    This class handles the creation of XML structures for trade data, including
    cashflows, calendars, and fees. It provides error handling and XML formatting
    capabilities with proper element nesting and data validation.
    """
    
    def __init__(self, logger: logging.Logger):
        """
        Initialize the XMLGenerator with a logger.
        
        Args:
            logger: Logger instance for tracking XML generation operations
        """
        self.logger = logger
    
    def create_xml_element(self, parent, tag: str, records, exclude_keys=None):
        """
        Create XML elements from a collection of record dictionaries.
        
        Converts a list of records into XML elements under a parent container.
        Handles camelCase conversion for element tags and excludes specified keys.
        
        Args:
            parent: Parent XML element to attach the new elements to
            tag: Tag name for the container element (e.g., 'principleFlows')
            records: List of dictionaries containing record data
            exclude_keys: Set of dictionary keys to exclude from XML output
            
        Returns:
            The created container XML element with child record elements
            
        Example:
            Creates XML structure like:
            <principleFlows>
                <principleFlow>
                    <amount>1000.00</amount>
                    <date>2024-01-01</date>
                </principleFlow>
            </principleFlows>
        """
        if exclude_keys is None:
            exclude_keys = set()
        
        container = ET.SubElement(parent, tag)
        
        # Convert container tag to individual element tag (camelCase)
        individual_tag_mapping = {
            'principleFlows': 'principleFlow',
            'interestRateFlows': 'interestRateFlow', 
            'interestPaymentFlows': 'interestPaymentFlow',
            'amortizationFlows': 'amortizationFlow'
        }
        individual_tag = individual_tag_mapping.get(tag, tag.rstrip('s'))  # fallback to removing 's'
        
        for record in records:
            record_element = ET.SubElement(container, individual_tag)
            
            for key, value in record.items():
                if key not in exclude_keys:
                    field_element = ET.SubElement(record_element, str(key))
                    field_element.text = str(value).strip() if pd.notna(value) else ""
        
        return container
    
    def create_trade_xml(self, trade_record, cashflow_processor, calendar_processor, fee_processor):
        """
        Create a complete XML structure for a single trade record.
        
        Generates a comprehensive XML document containing trade data along with
        associated cashflows, calendars, and fees. Includes error handling for
        each section to ensure partial XML generation on failures.
        
        Args:
            trade_record: Dictionary containing the main trade record data
            cashflow_processor: CashflowProcessor instance for retrieving cashflow data
            calendar_processor: CalendarProcessor instance for retrieving calendar data
            fee_processor: FeeProcessor instance for retrieving fee data
            
        Returns:
            XML Element representing the complete trade structure with nested data
            
        Raises:
            CSVToXMLConverterError: If trade record is invalid or XML creation fails
            
        XML Structure Generated:
            <trade>
                <tradeField1>value1</tradeField1>
                <calendars>
                    <calendar>...</calendar>
                </calendars>
                <cashflows>
                    <principleFlows>...</principleFlows>
                    <interestRateFlows>...</interestRateFlows>
                    <interestPaymentFlows>...</interestPaymentFlows>
                    <amortizationFlows>...</amortizationFlows>
                </cashflows>
                <fees>
                    <fee>...</fee>
                </fees>
            </trade>
        """
        try:
            # Production optimization: validate input data
            if not trade_record or not isinstance(trade_record, dict):
                raise CSVToXMLConverterError("Invalid trade record provided")
                
            # Create root Trade element
            trade_elem = ET.Element("trade")
            
            # Add all trade fields to the Trade element (including refNo)
            for key, value in trade_record.items():
                field_element = ET.SubElement(trade_elem, str(key))
                field_element.text = str(value).strip() if pd.notna(value) else ""
            
            # Get refNo for linking with validation
            ref_no = trade_record.get('refNo', '').strip()
            
            if not ref_no:
                self.logger.warning(f"Missing or empty refNo in trade record")
                # Still continue processing with empty refNo
            
            # Define linking fields for subsections (exclude refNo from cashflows/fees/calendars)
            linking_fields = {'refNo'}
            
            # Create Calendars section first with error handling
            try:
                calendar_records = calendar_processor.get_calendar_records(ref_no)
                if calendar_records:
                    calendars_elem = ET.SubElement(trade_elem, "calendars")
                    calendar_linking_fields = {'refNo'}
                    
                    for record in calendar_records:
                        calendar_element = ET.SubElement(calendars_elem, "calendar")
                        for key, value in record.items():
                            if key not in calendar_linking_fields:
                                field_element = ET.SubElement(calendar_element, str(key))
                                field_element.text = str(value).strip() if pd.notna(value) else ""
            except Exception as e:
                self.logger.error(f"Error processing calendar records for refNo {ref_no}: {e}")
                # Continue processing other sections
            
            # Create Cashflows section with error handling
            cashflows_elem = ET.SubElement(trade_elem, "cashflows")
            
            try:
                # Get cashflow records
                cashflow_data = cashflow_processor.get_cashflow_records(ref_no)
                
                # Add each cashflow type
                cashflow_mapping = {
                    'principle': 'principleFlows',
                    'interest_rate': 'interestRateFlows',
                    'interest_payment': 'interestPaymentFlows',
                    'amortization': 'amortizationFlows'
                }
                
                for cashflow_type, xml_tag in cashflow_mapping.items():
                    if cashflow_data.get(cashflow_type):
                        self.create_xml_element(cashflows_elem, xml_tag, cashflow_data[cashflow_type], linking_fields)
                        
            except Exception as e:
                self.logger.error(f"Error processing cashflow records for refNo {ref_no}: {e}")
                # Continue processing other sections
            
            # Create Fees section with error handling  
            try:
                fee_records = fee_processor.get_fee_records(ref_no)
                if fee_records:
                    fees_elem = ET.SubElement(trade_elem, "fees")
                    
                    for record in fee_records:
                        fee_element = ET.SubElement(fees_elem, "fee")
                        for key, value in record.items():
                            if key not in linking_fields:
                                field_element = ET.SubElement(fee_element, str(key))
                                field_element.text = str(value).strip() if pd.notna(value) else ""
            except Exception as e:
                self.logger.error(f"Error processing fee records for refNo {ref_no}: {e}")
                # Continue processing - fees section optional
            
            return trade_elem
            
        except Exception as e:
            self.logger.error(f"Error creating XML for trade record: {e}")
            raise CSVToXMLConverterError(f"Failed to create XML for trade record: {e}")
    
    def prettify_xml(self, element):
        """
        Convert XML element to a formatted, human-readable string.
        
        Takes an XML element and formats it with proper indentation and line breaks
        for improved readability. Uses minidom for consistent formatting.
        
        Args:
            element: XML Element to format and convert to string
            
        Returns:
            Prettified XML string with proper indentation and formatting
            
        Raises:
            CSVToXMLConverterError: If XML formatting fails
            
        Example:
            Input: <trade><amount>100</amount></trade>
            Output: 
            <?xml version="1.0" ?>
            <trade>
              <amount>100</amount>
            </trade>
        """
        try:
            rough_string = ET.tostring(element, 'unicode')
            reparsed = minidom.parseString(rough_string)
            return reparsed.toprettyxml(indent="  ")
        except Exception as e:
            self.logger.error(f"Error prettifying XML: {e}")
            raise CSVToXMLConverterError(f"Failed to prettify XML: {e}")

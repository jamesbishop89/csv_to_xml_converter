"""
XML generation functionality.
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
    """Handles XML generation"""
    
    def __init__(self, logger: logging.Logger):
        self.logger = logger
    
    def create_xml_element(self, parent, tag: str, records, exclude_keys=None):
        """
        Create XML elements from a list of records
        
        Args:
            parent: Parent XML element
            tag: Tag name for the container element
            records: List of record dictionaries
            exclude_keys: Set of keys to exclude from XML output
            
        Returns:
            The created container element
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
                    field_element.text = str(value) if pd.notna(value) else ""
        
        return container
    
    def create_trade_xml(self, trade_record, cashflow_processor, calendar_processor, fee_processor):
        """
        Create XML structure for a single trade record
        
        Args:
            trade_record: Dictionary containing trade record data
            cashflow_processor: Processor for cashflow data
            calendar_processor: Processor for calendar data
            fee_processor: Processor for fee data
            
        Returns:
            XML Element representing the complete trade structure
        """
        try:
            # Create root Trade element
            trade_elem = ET.Element("trade")
            
            # Add all trade fields to the Trade element
            for key, value in trade_record.items():
                field_element = ET.SubElement(trade_elem, str(key))
                field_element.text = str(value) if pd.notna(value) else ""
            
            # Get refNo for linking
            ref_no = trade_record.get('refNo', '')
            
            if not ref_no:
                self.logger.warning(f"Missing refNo in trade record: {trade_record}")
            
            # Create Calendars section first
            calendar_records = calendar_processor.get_calendar_records(ref_no)
            if calendar_records:
                calendars_elem = ET.SubElement(trade_elem, "calendars")
                calendar_linking_fields = {'refNo'}
                
                for record in calendar_records:
                    calendar_element = ET.SubElement(calendars_elem, "calendar")
                    for key, value in record.items():
                        if key not in calendar_linking_fields:
                            field_element = ET.SubElement(calendar_element, str(key))
                            field_element.text = str(value) if pd.notna(value) else ""
            
            # Create Cashflows section
            cashflows_elem = ET.SubElement(trade_elem, "cashflows")
            
            # Get cashflow records
            cashflow_data = cashflow_processor.get_cashflow_records(ref_no)
            
            # Add each cashflow type
            linking_fields = {'refNo'}
            
            cashflow_mapping = {
                'principle': 'principleFlows',
                'interest_rate': 'interestRateFlows',
                'interest_payment': 'interestPaymentFlows',
                'amortization': 'amortizationFlows'
            }
            
            for cashflow_type, xml_tag in cashflow_mapping.items():
                if cashflow_data[cashflow_type]:
                    self.create_xml_element(cashflows_elem, xml_tag, cashflow_data[cashflow_type], linking_fields)
            
            # Create Fees section
            fee_records = fee_processor.get_fee_records(ref_no)
            if fee_records:
                fees_elem = ET.SubElement(trade_elem, "fees")
                
                for record in fee_records:
                    fee_element = ET.SubElement(fees_elem, "fee")
                    for key, value in record.items():
                        if key not in linking_fields:
                            field_element = ET.SubElement(fee_element, str(key))
                            field_element.text = str(value) if pd.notna(value) else ""
            
            return trade_elem
            
        except Exception as e:
            self.logger.error(f"Error creating XML for trade record: {e}")
            raise CSVToXMLConverterError(f"Failed to create XML for trade record: {e}")
    
    def prettify_xml(self, element):
        """
        Convert XML element to prettified string
        
        Args:
            element: XML Element to prettify
            
        Returns:
            Prettified XML string
        """
        try:
            rough_string = ET.tostring(element, 'unicode')
            reparsed = minidom.parseString(rough_string)
            return reparsed.toprettyxml(indent="  ")
        except Exception as e:
            self.logger.error(f"Error prettifying XML: {e}")
            raise CSVToXMLConverterError(f"Failed to prettify XML: {e}")

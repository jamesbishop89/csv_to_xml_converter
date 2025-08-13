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
        
        for record in records:
            record_element = ET.SubElement(container, tag.rstrip('s'))  # Remove 's' for individual element
            
            for key, value in record.items():
                if key not in exclude_keys:
                    field_element = ET.SubElement(record_element, str(key))
                    field_element.text = str(value) if pd.notna(value) else ""
        
        return container
    
    def create_trade_xml(self, trade_record, cashflow_processor, calendar_processor):
        """
        Create XML structure for a single trade record
        
        Args:
            trade_record: Dictionary containing trade record data
            cashflow_processor: Processor for cashflow data
            calendar_processor: Processor for calendar data
            
        Returns:
            XML Element representing the complete trade structure
        """
        try:
            # Create root Trade element
            trade_elem = ET.Element("Trade")
            
            # Add all trade fields to the Trade element
            for key, value in trade_record.items():
                field_element = ET.SubElement(trade_elem, str(key))
                field_element.text = str(value) if pd.notna(value) else ""
            
            # Get TICKETNO and REFNO for linking
            ticket_no = trade_record.get('TICKETNO', '')
            ref_no = trade_record.get('REFNO', '')
            
            if not ticket_no or not ref_no:
                self.logger.warning(f"Missing TICKETNO or REFNO in trade record: {trade_record}")
            
            # Create Calendars section first
            calendar_records = calendar_processor.get_calendar_records(ref_no)
            if calendar_records:
                calendars_elem = ET.SubElement(trade_elem, "Calendars")
                calendar_linking_fields = {'REFER_CODE', 'REFER_NO'}
                
                for record in calendar_records:
                    calendar_element = ET.SubElement(calendars_elem, "Calendar")
                    for key, value in record.items():
                        if key not in calendar_linking_fields:
                            field_element = ET.SubElement(calendar_element, str(key))
                            field_element.text = str(value) if pd.notna(value) else ""
            
            # Create Cashflows section
            cashflows_elem = ET.SubElement(trade_elem, "Cashflows")
            
            # Get cashflow records
            cashflow_data = cashflow_processor.get_cashflow_records(ticket_no, ref_no)
            
            # Add each cashflow type
            linking_fields = {'TICKETNO', 'REFNO'}
            
            cashflow_mapping = {
                'principle': 'PrincipleFlows',
                'interest_rate': 'InterestRateFlows',
                'interest_payment': 'InterestPaymentFlows',
                'amortization': 'AmortizationFlows'
            }
            
            for cashflow_type, xml_tag in cashflow_mapping.items():
                if cashflow_data[cashflow_type]:
                    self.create_xml_element(cashflows_elem, xml_tag, cashflow_data[cashflow_type], linking_fields)
            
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

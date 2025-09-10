"""
Unit tests for XMLGenerator class
"""
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import Mock
from src.xml_generator import XMLGenerator
from src.cashflow_processor import CashflowProcessor
from src.calendar_processor import CalendarProcessor  
from src.fee_processor import FeeProcessor
import pandas as pd


class TestXMLGenerator(unittest.TestCase):
    """Test cases for XMLGenerator class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.logger = Mock()
        self.xml_generator = XMLGenerator(self.logger)
        
        # Create mock processors with sample data
        self.setup_mock_processors()
    
    def setup_mock_processors(self):
        """Set up mock processors with sample data"""
        # Mock cashflow processor
        self.cashflow_processor = Mock(spec=CashflowProcessor)
        self.cashflow_processor.get_cashflow_records.return_value = {
            'principle': [
                {'amount': '100000', 'date': '2025-01-01'},
                {'amount': '200000', 'date': '2025-02-01'}
            ],
            'interest_rate': [
                {'rate': '5.25', 'effectiveDate': '2025-01-01'}
            ],
            'interest_payment': [
                {'paymentAmount': '2625.00', 'paymentDate': '2025-01-31'}
            ],
            'amortization': [
                {'amortAmount': '25000.00', 'amortDate': '2025-03-01'}
            ]
        }
        
        # Mock calendar processor
        self.calendar_processor = Mock(spec=CalendarProcessor)
        self.calendar_processor.get_calendar_records.return_value = [
            {'calendarType': 'BUSINESS', 'holidayDate': '2025-01-01', 'description': 'New Year'}
        ]
        
        # Mock fee processor
        self.fee_processor = Mock(spec=FeeProcessor)
        self.fee_processor.get_fee_records.return_value = [
            {'feeType': 'MANAGEMENT', 'feeAmount': '500.00', 'feeDate': '2025-01-01'}
        ]
    
    def test_create_trade_xml_success(self):
        """Test successful trade XML creation"""
        trade_record = {
            'ticketNo': 'T001',
            'refNo': 'REF001',
            'tradeType': 'BUY',
            'amount': '1000000'
        }
        
        trade_xml = self.xml_generator.create_trade_xml(
            trade_record,
            self.cashflow_processor,
            self.calendar_processor,
            self.fee_processor
        )
        
        # Check root element
        self.assertEqual(trade_xml.tag, 'trade')
        
        # Check trade fields are present (excluding refNo linking field)
        ticket_elem = trade_xml.find('ticketNo')
        self.assertIsNotNone(ticket_elem)
        self.assertEqual(ticket_elem.text, 'T001')
        
        trade_type_elem = trade_xml.find('tradeType')
        self.assertIsNotNone(trade_type_elem)
        self.assertEqual(trade_type_elem.text, 'BUY')
        
        # Check refNo is excluded from trade fields (used only for linking)
        ref_no_elem = trade_xml.find('refNo')
        self.assertIsNone(ref_no_elem)
        
        # Check calendars section
        calendars_elem = trade_xml.find('calendars')
        self.assertIsNotNone(calendars_elem)
        
        calendar_elem = calendars_elem.find('calendar')
        self.assertIsNotNone(calendar_elem)
        
        # Check cashflows section
        cashflows_elem = trade_xml.find('cashflows')
        self.assertIsNotNone(cashflows_elem)
        
        # Check principle flows
        principle_flows = cashflows_elem.find('principleFlows')
        self.assertIsNotNone(principle_flows)
        
        # Check fees section
        fees_elem = trade_xml.find('fees')
        self.assertIsNotNone(fees_elem)
        
        fee_elem = fees_elem.find('fee')
        self.assertIsNotNone(fee_elem)
    
    def test_create_trade_xml_empty_trade_record(self):
        """Test XML creation with empty trade record"""
        with self.assertRaises(Exception):
            self.xml_generator.create_trade_xml(
                {},
                self.cashflow_processor,
                self.calendar_processor,
                self.fee_processor
            )
    
    def test_create_trade_xml_none_trade_record(self):
        """Test XML creation with None trade record"""
        with self.assertRaises(Exception):
            self.xml_generator.create_trade_xml(
                None,
                self.cashflow_processor,
                self.calendar_processor,
                self.fee_processor
            )
    
    def test_create_trade_xml_missing_refno(self):
        """Test XML creation with missing refNo"""
        trade_record = {
            'ticketNo': 'T001',
            'tradeType': 'BUY',
            'amount': '1000000'
            # No refNo
        }
        
        trade_xml = self.xml_generator.create_trade_xml(
            trade_record,
            self.cashflow_processor,
            self.calendar_processor,
            self.fee_processor
        )
        
        # Should still create XML but log warning
        self.assertEqual(trade_xml.tag, 'trade')
        self.logger.warning.assert_called()
    
    def test_create_trade_xml_empty_refno(self):
        """Test XML creation with empty refNo"""
        trade_record = {
            'ticketNo': 'T001',
            'refNo': '',  # Empty refNo
            'tradeType': 'BUY',
            'amount': '1000000'
        }
        
        trade_xml = self.xml_generator.create_trade_xml(
            trade_record,
            self.cashflow_processor,
            self.calendar_processor,
            self.fee_processor
        )
        
        # Should still create XML but log warning
        self.assertEqual(trade_xml.tag, 'trade')
        self.logger.warning.assert_called()
    
    def test_create_trade_xml_processor_errors(self):
        """Test XML creation with processor errors"""
        # Make processors raise exceptions
        self.cashflow_processor.get_cashflow_records.side_effect = Exception("Cashflow error")
        self.calendar_processor.get_calendar_records.side_effect = Exception("Calendar error")
        self.fee_processor.get_fee_records.side_effect = Exception("Fee error")
        
        trade_record = {
            'ticketNo': 'T001',
            'refNo': 'REF001',
            'tradeType': 'BUY',
            'amount': '1000000'
        }
        
        # Should still create XML but log errors
        trade_xml = self.xml_generator.create_trade_xml(
            trade_record,
            self.cashflow_processor,
            self.calendar_processor,
            self.fee_processor
        )
        
        self.assertEqual(trade_xml.tag, 'trade')
        
        # Should have logged errors for each processor failure
        error_calls = self.logger.error.call_args_list
        self.assertTrue(len(error_calls) >= 3)  # At least 3 error logs
    
    def test_create_trade_xml_no_calendar_data(self):
        """Test XML creation with no calendar data"""
        self.calendar_processor.get_calendar_records.return_value = []
        
        trade_record = {
            'ticketNo': 'T001',
            'refNo': 'REF001',
            'tradeType': 'BUY'
        }
        
        trade_xml = self.xml_generator.create_trade_xml(
            trade_record,
            self.cashflow_processor,
            self.calendar_processor,
            self.fee_processor
        )
        
        # Should not have calendars section
        calendars_elem = trade_xml.find('calendars')
        self.assertIsNone(calendars_elem)
    
    def test_create_trade_xml_no_fee_data(self):
        """Test XML creation with no fee data"""
        self.fee_processor.get_fee_records.return_value = []
        
        trade_record = {
            'ticketNo': 'T001',
            'refNo': 'REF001',
            'tradeType': 'BUY'
        }
        
        trade_xml = self.xml_generator.create_trade_xml(
            trade_record,
            self.cashflow_processor,
            self.calendar_processor,
            self.fee_processor
        )
        
        # Should not have fees section
        fees_elem = trade_xml.find('fees')
        self.assertIsNone(fees_elem)
    
    def test_create_xml_element_success(self):
        """Test successful XML element creation"""
        parent = ET.Element("parent")
        records = [
            {'field1': 'value1', 'field2': 'value2', 'refNo': 'REF001'},
            {'field1': 'value3', 'field2': 'value4', 'refNo': 'REF001'}
        ]
        linking_fields = {'refNo'}
        
        self.xml_generator.create_xml_element(parent, "testTag", records, linking_fields)
        
        # Check that testTag element was created
        test_elem = parent.find("testTag")
        self.assertIsNotNone(test_elem)
        
        # Check that individual records are created with specific tag names
        record_elems = test_elem.findall("testRecord")  # Should be testTag minus 's'
        if len(record_elems) == 0:
            # Fallback to generic individual tag
            record_elems = test_elem.findall("*")  # Any child elements
        
        self.assertEqual(len(record_elems), 2)
        
        # Check that linking fields are excluded
        for record_elem in record_elems:
            ref_no_elem = record_elem.find('refNo')
            self.assertIsNone(ref_no_elem)
            
            # Check that other fields are included
            field1_elem = record_elem.find('field1')
            self.assertIsNotNone(field1_elem)
    
    def test_prettify_xml_success(self):
        """Test successful XML prettification"""
        element = ET.Element("test")
        child = ET.SubElement(element, "child")
        child.text = "value"
        
        pretty_xml = self.xml_generator.prettify_xml(element)
        
        self.assertIsInstance(pretty_xml, str)
        self.assertIn("<test>", pretty_xml)
        self.assertIn("<child>", pretty_xml)
        self.assertIn("value", pretty_xml)
    
    def test_prettify_xml_error_handling(self):
        """Test XML prettification error handling"""
        # Pass invalid element to trigger error
        with self.assertRaises(Exception):
            self.xml_generator.prettify_xml("invalid_element")
    
    def test_camel_case_xml_tags(self):
        """Test that XML uses camelCase tags"""
        trade_record = {
            'ticketNo': 'T001',
            'refNo': 'REF001',
            'tradeType': 'BUY'
        }
        
        trade_xml = self.xml_generator.create_trade_xml(
            trade_record,
            self.cashflow_processor,
            self.calendar_processor,
            self.fee_processor
        )
        
        # Check camelCase element names
        cashflows_elem = trade_xml.find('cashflows')
        self.assertIsNotNone(cashflows_elem)
        
        # Check camelCase cashflow types
        principle_flows = cashflows_elem.find('principleFlows')
        self.assertIsNotNone(principle_flows)
        
        interest_rate_flows = cashflows_elem.find('interestRateFlows')
        self.assertIsNotNone(interest_rate_flows)
        
        interest_payment_flows = cashflows_elem.find('interestPaymentFlows')
        self.assertIsNotNone(interest_payment_flows)
        
        amortization_flows = cashflows_elem.find('amortizationFlows')
        self.assertIsNotNone(amortization_flows)

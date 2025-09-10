# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-08-13

### Added
- Initial release of CSV to XML Converter
- Modular Python package architecture with separated concerns
- Support for processing multiple CSV file types:
  - Trade records (main data)
  - Principle cashflows
  - Interest rate data
  - Interest payment flows
  - Amortization schedules
  - Calendar/holiday data
- Automatic data linking between related records across files
- Command-line interface with comprehensive options
- Configurable logging levels (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- Pretty-formatted XML output with proper indentation
- Robust error handling and validation
- Comprehensive documentation and setup files

### Features
- **Data Processing**: Intelligent linking of records using TICKETNO and REFNO fields
- **Calendar Matching**: Smart concatenation and zero-padding for calendar record matching
- **XML Generation**: Clean, structured XML output with separate sections for calendars and cashflows
- **Error Recovery**: Graceful handling of missing data and partial processing capabilities
- **Flexible Configuration**: Customizable file paths and output directories
- **Logging**: Detailed logging with configurable verbosity levels

### Technical Details
- Python 3.8+ compatibility
- Pandas-based CSV processing
- XML.etree.ElementTree for XML generation
- Modular design for easy extension and maintenance
- Comprehensive unit testing structure ready for implementation

### Project Structure
```
src/
├── __init__.py              # Package initialization
├── config.py                # Configuration and error handling
├── data_loader.py           # CSV file loading
├── cashflow_processor.py    # Cashflow data processing
├── calendar_processor.py    # Calendar data processing  
├── xml_generator.py         # XML generation and formatting
├── converter.py             # Main conversion orchestration
└── cli.py                   # Command-line interface
```

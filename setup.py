#!/usr/bin/env python3

"""
Setup script for CSV to XML Converter

This script installs the CSV to XML converter package and its dependencies.
Run: python setup.py install
"""

from setuptools import setup, find_packages
import pathlib

# Read the README file for long description
here = pathlib.Path(__file__).parent.resolve()
long_description = (here / "README.md").read_text(encoding="utf-8") if (here / "README.md").exists() else ""

# Read requirements from requirements.txt
def read_requirements():
    """Read and parse requirements from requirements.txt file."""
    requirements = []
    try:
        with open(here / "requirements.txt", 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                # Skip empty lines and comments
                if line and not line.startswith('#'):
                    requirements.append(line)
    except FileNotFoundError:
        # Fallback to default requirements if file not found
        requirements = ["pandas>=1.5.0"]
    return requirements

setup(
    name="csv-to-xml-converter",
    version="1.0.0",
    author="James Bishop",
    description="A robust CSV to XML converter for financial trade data with camelCase output format",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/jamesbishop89/csv_to_xml_converter",
    project_urls={
        "Bug Reports": "https://github.com/jamesbishop89/csv_to_xml_converter/issues",
        "Source": "https://github.com/jamesbishop89/csv_to_xml_converter",
    },
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Financial and Insurance Industry",
        "Topic :: Office/Business :: Financial",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
    ],
    keywords="csv, xml, converter, financial, trade, data-processing",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "setuptools>=45.0.0",
            "wheel>=0.36.0",
            "coverage>=6.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "csv-to-xml=src.cli:main",
        ],
    },
    include_package_data=True,
    package_data={
        "src": ["*.py"],
    },
)

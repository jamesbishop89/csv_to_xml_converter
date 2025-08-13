"""
Setup configuration for CSV to XML Converter
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="csv-to-xml-converter",
    version="1.0.0",
    author="James",
    description="A Python tool that converts financial CSV data files into structured XML format",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Financial and Insurance Industry",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.8",
    install_requires=[
        "pandas>=1.3.0",
    ],
    entry_points={
        "console_scripts": [
            "csv-to-xml=src.cli:main",
        ],
    },
    project_urls={
        "Bug Reports": "https://github.com/yourusername/csv-to-xml-converter/issues",
        "Source": "https://github.com/yourusername/csv-to-xml-converter",
    },
)

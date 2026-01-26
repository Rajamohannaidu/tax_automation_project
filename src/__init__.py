"""
Tax Automation System - Source Package
=======================================
Student: K Niranjan Babu (2023AC05464)
Organization: Tech Mahindra Limited, Vijayawada
"""

__version__ = "1.0.0"
__author__ = "K Niranjan Babu (2023AC05464)"

from .data_preprocessing import TaxDataPreprocessor
from .document_classification import DocumentClassifier
from .compliance_validation import ComplianceValidator
from .tax_filing_automation import TaxFilingAutomation

__all__ = [
    'TaxDataPreprocessor',
    'DocumentClassifier', 
    'ComplianceValidator',
    'TaxFilingAutomation'
]
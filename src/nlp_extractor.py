"""
NLP Text Extraction Module
Extracts structured information from unstructured text
"""

import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass
import numpy as np

@dataclass
class ExtractedEntity:
    """Container for extracted entity"""
    type: str
    value: str
    confidence: float
    position: Tuple[int, int]

class RegexExtractor:
    """Uses regex patterns to extract information"""
    
    def __init__(self):
        # Indian patterns
        self.patterns = {
            'pan': r'[A-Z]{5}[0-9]{4}[A-Z]{1}',
            'gstin': r'\d{2}[A-Z]{5}\d{4}[A-Z]{1}[Z]{1}[0-9A-Z]{1}',
            'amount': r'[₹Rs\.?\s]*\s*[\d,]+\.?\d*',
            'percentage': r'\d+\.?\d*\s*%',
            'email': r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
            'phone': r'[\+]?[0-9]{2,3}?[-\s\.]?[0-9]{10}',
            'invoice_number': r'(?:INV|INVOICE|Bill No\.?)[:\s#]*([A-Z0-9\-\/]+)',
            'date': r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}',
        }
    
    def extract_pan(self, text: str) -> List[str]:
        """Extract PAN numbers"""
        matches = re.findall(self.patterns['pan'], text.upper())
        return list(set(matches))  # Remove duplicates
    
    def extract_gstin(self, text: str) -> List[str]:
        """Extract GSTIN numbers"""
        matches = re.findall(self.patterns['gstin'], text.upper())
        return list(set(matches))
    
    def extract_amounts(self, text: str) -> List[float]:
        """Extract monetary amounts"""
        matches = re.findall(self.patterns['amount'], text)
        amounts = []
        for match in matches:
            # Clean and convert
            clean = re.sub(r'[₹Rs\.,\s]', '', match)
            try:
                amounts.append(float(clean))
            except ValueError:
                continue
        return amounts
    
    def extract_invoice_numbers(self, text: str) -> List[str]:
        """Extract invoice numbers"""
        matches = re.findall(self.patterns['invoice_number'], text, re.IGNORECASE)
        return list(set(matches))
    
    def extract_emails(self, text: str) -> List[str]:
        """Extract email addresses"""
        matches = re.findall(self.patterns['email'], text)
        return list(set(matches))
    
    def extract_phone_numbers(self, text: str) -> List[str]:
        """Extract phone numbers"""
        matches = re.findall(self.patterns['phone'], text)
        return list(set(matches))
    
    def extract_percentages(self, text: str) -> List[float]:
        """Extract percentage values"""
        matches = re.findall(self.patterns['percentage'], text)
        percentages = []
        for match in matches:
            clean = match.replace('%', '').strip()
            try:
                percentages.append(float(clean))
            except ValueError:
                continue
        return percentages


class DateExtractor:
    """Extracts and parses dates"""
    
    def __init__(self):
        self.date_formats = [
            '%d/%m/%Y',
            '%d-%m-%Y',
            '%d/%m/%y',
            '%d-%m-%y',
            '%Y-%m-%d',
            '%d %B %Y',
            '%d %b %Y',
            '%B %d, %Y',
            '%b %d, %Y'
        ]
    
    def extract_dates(self, text: str) -> List[datetime]:
        """Extract dates from text"""
        dates = []
        
        # Find date-like patterns
        date_patterns = [
            r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}',
            r'\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}',
            r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},\s+\d{4}'
        ]
        
        for pattern in date_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                parsed = self.parse_date(match)
                if parsed:
                    dates.append(parsed)
        
        return dates
    
    def parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse date string to datetime object"""
        for fmt in self.date_formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        return None
    
    def extract_latest_date(self, text: str) -> Optional[datetime]:
        """Extract the most recent date from text"""
        dates = self.extract_dates(text)
        return max(dates) if dates else None


class AmountExtractor:
    """Specialized amount extraction with context"""
    
    def __init__(self):
        self.amount_keywords = {
            'total': ['total', 'grand total', 'amount payable', 'net amount'],
            'subtotal': ['subtotal', 'sub total', 'sub-total'],
            'tax': ['tax', 'gst', 'vat', 'service tax', 'cgst', 'sgst', 'igst'],
            'discount': ['discount', 'rebate', 'deduction'],
            'tds': ['tds', 'tax deducted']
        }
    
    def extract_amount_with_context(self, text: str, 
                                    context_type: str = 'total') -> Optional[float]:
        """
        Extract amount with specific context
        
        Parameters:
        -----------
        text : str
            Input text
        context_type : str
            Type of amount to find (total, subtotal, tax, discount, tds)
        """
        keywords = self.amount_keywords.get(context_type, [])
        
        for keyword in keywords:
            # Look for pattern: keyword followed by amount
            pattern = rf'{keyword}[:\s]*[₹Rs\.?\s]*[\d,]+\.?\d*'
            matches = re.findall(pattern, text, re.IGNORECASE)
            
            if matches:
                # Extract numeric value
                amount_str = re.search(r'[\d,]+\.?\d*', matches[0])
                if amount_str:
                    clean = amount_str.group().replace(',', '')
                    try:
                        return float(clean)
                    except ValueError:
                        continue
        
        return None
    
    def extract_all_amounts_with_labels(self, text: str) -> Dict[str, float]:
        """Extract all labeled amounts from text"""
        amounts = {}
        
        for context_type in self.amount_keywords.keys():
            amount = self.extract_amount_with_context(text, context_type)
            if amount:
                amounts[context_type] = amount
        
        return amounts


class AddressParser:
    """Extracts and parses addresses"""
    
    def __init__(self):
        self.indian_states = [
            'andhra pradesh', 'arunachal pradesh', 'assam', 'bihar',
            'chhattisgarh', 'goa', 'gujarat', 'haryana', 'himachal pradesh',
            'jharkhand', 'karnataka', 'kerala', 'madhya pradesh', 'maharashtra',
            'manipur', 'meghalaya', 'mizoram', 'nagaland', 'odisha', 'punjab',
            'rajasthan', 'sikkim', 'tamil nadu', 'telangana', 'tripura',
            'uttar pradesh', 'uttarakhand', 'west bengal'
        ]
        
        self.pincode_pattern = r'\b\d{6}\b'
    
    def extract_pincode(self, text: str) -> Optional[str]:
        """Extract Indian pincode"""
        matches = re.findall(self.pincode_pattern, text)
        return matches[0] if matches else None
    
    def extract_state(self, text: str) -> Optional[str]:
        """Extract Indian state name"""
        text_lower = text.lower()
        for state in self.indian_states:
            if state in text_lower:
                return state.title()
        return None
    
    def extract_address_block(self, text: str) -> Optional[str]:
        """Extract address block (heuristic-based)"""
        lines = text.split('\n')
        
        # Look for lines with pincode
        for i, line in enumerate(lines):
            if re.search(self.pincode_pattern, line):
                # Take previous 2-3 lines as address
                start_idx = max(0, i - 3)
                address_lines = lines[start_idx:i+1]
                return '\n'.join(address_lines).strip()
        
        return None


class EntityExtractor:
    """High-level entity extraction"""
    
    def __init__(self):
        self.regex_extractor = RegexExtractor()
        self.date_extractor = DateExtractor()
        self.amount_extractor = AmountExtractor()
        self.address_parser = AddressParser()
    
    def extract_all_entities(self, text: str) -> Dict:
        """Extract all entities from text"""
        return {
            'pan': self.regex_extractor.extract_pan(text),
            'gstin': self.regex_extractor.extract_gstin(text),
            'amounts': self.regex_extractor.extract_amounts(text),
            'labeled_amounts': self.amount_extractor.extract_all_amounts_with_labels(text),
            'invoice_numbers': self.regex_extractor.extract_invoice_numbers(text),
            'emails': self.regex_extractor.extract_emails(text),
            'phone_numbers': self.regex_extractor.extract_phone_numbers(text),
            'percentages': self.regex_extractor.extract_percentages(text),
            'dates': self.date_extractor.extract_dates(text),
            'pincode': self.address_parser.extract_pincode(text),
            'state': self.address_parser.extract_state(text),
            'address': self.address_parser.extract_address_block(text)
        }
    
    def extract_invoice_data(self, text: str) -> Dict:
        """Extract invoice-specific data"""
        entities = self.extract_all_entities(text)
        
        return {
            'invoice_number': entities['invoice_numbers'][0] if entities['invoice_numbers'] else None,
            'date': entities['dates'][0] if entities['dates'] else None,
            'pan': entities['pan'][0] if entities['pan'] else None,
            'gstin': entities['gstin'][0] if entities['gstin'] else None,
            'total_amount': entities['labeled_amounts'].get('total'),
            'tax_amount': entities['labeled_amounts'].get('tax'),
            'tds_amount': entities['labeled_amounts'].get('tds'),
            'pincode': entities['pincode'],
            'state': entities['state']
        }


class NLPExtractor:
    """Main NLP extraction class"""
    
    def __init__(self):
        self.entity_extractor = EntityExtractor()
    
    def extract_from_text(self, text: str) -> Dict:
        """
        Extract structured data from text
        
        Parameters:
        -----------
        text : str
            Input text (from OCR or file)
        
        Returns:
        --------
        dict
            Extracted entities and structured data
        """
        return self.entity_extractor.extract_all_entities(text)
    
    def extract_from_invoice(self, text: str) -> Dict:
        """Extract data specifically for invoices"""
        return self.entity_extractor.extract_invoice_data(text)
    
    def process_document(self, text: str, document_type: str = 'invoice') -> Dict:
        """
        Process document based on type
        
        Parameters:
        -----------
        text : str
            Input text
        document_type : str
            Type of document (invoice, receipt, etc.)
        
        Returns:
        --------
        dict
            Processed data
        """
        if document_type.lower() in ['invoice', 'bill']:
            return self.extract_from_invoice(text)
        else:
            return self.extract_from_text(text)
    
    def validate_extraction(self, extracted_data: Dict) -> Dict[str, bool]:
        """Validate extracted data"""
        validations = {
            'has_amount': bool(extracted_data.get('total_amount')),
            'has_date': bool(extracted_data.get('date')),
            'has_invoice_number': bool(extracted_data.get('invoice_number')),
            'has_tax_id': bool(extracted_data.get('pan') or extracted_data.get('gstin')),
            'has_location': bool(extracted_data.get('pincode') or extracted_data.get('state'))
        }
        
        validations['is_complete'] = all([
            validations['has_amount'],
            validations['has_date'],
            validations['has_invoice_number']
        ])
        
        return validations


# Usage example
if __name__ == "__main__":
    print("="*60)
    print("NLP TEXT EXTRACTION MODULE")
    print("="*60)
    
    # Sample invoice text
    sample_text = """
    INVOICE NO: INV-2024-001
    Date: 15/01/2024
    
    Vendor: ABC Trading Company
    GSTIN: 27AABCU9603R1ZM
    PAN: AABCU9603R
    
    Bill To:
    XYZ Corporation
    Address: 123 MG Road, Mumbai, Maharashtra
    Pincode: 400001
    
    Item Description:
    Office Supplies - ₹10,000
    Professional Fees - ₹20,000
    
    Subtotal: ₹30,000
    GST (18%): ₹5,400
    Total Amount: ₹35,400
    
    Payment Terms: Net 30 days
    """
    
    print("\nSample Invoice Text:")
    print(sample_text)
    
    print("\n" + "="*60)
    print("EXTRACTION RESULTS")
    print("="*60)
    
    # Initialize extractor
    nlp = NLPExtractor()
    
    # Extract data
    invoice_data = nlp.extract_from_invoice(sample_text)
    
    print("\nExtracted Invoice Data:")
    for key, value in invoice_data.items():
        print(f"  {key}: {value}")
    
    # Validate
    validations = nlp.validate_extraction(invoice_data)
    print("\nValidation Results:")
    for key, value in validations.items():
        status = "✓" if value else "✗"
        print(f"  {status} {key}")
    
    print("\n✓ Module ready for use")

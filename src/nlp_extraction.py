"""
NLP Extraction Module
Processes textual data to extract structured financial entities such as
invoice numbers, dates, amounts, tax rates, and identification numbers
"""

import re
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import spacy
from dateutil import parser as date_parser
import warnings
warnings.filterwarnings('ignore')


class NLPExtractor:
    """
    Natural Language Processing based entity extraction for financial documents
    """
    
    def __init__(self, use_spacy: bool = True):
        """
        Initialize NLP extractor
        
        Args:
            use_spacy (bool): Whether to use spaCy NER (requires model installation)
        """
        self.use_spacy = use_spacy
        
        # Try to load spaCy model
        if use_spacy:
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except:
                print("Warning: spaCy model not found. Install with: python -m spacy download en_core_web_sm")
                self.nlp = None
                self.use_spacy = False
        else:
            self.nlp = None
        
        # Define regex patterns for various entities
        self.patterns = {
            # Indian financial patterns
            'pan': re.compile(r'\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b'),
            'gstin': re.compile(r'\b\d{2}[A-Z]{5}\d{4}[A-Z]{1}[A-Z\d]{1}[Z]{1}[A-Z\d]{1}\b'),
            'invoice_number': re.compile(r'(?:Invoice|Bill|Receipt)\s*(?:No|Number|#)?:?\s*([A-Z0-9\-/]+)', re.IGNORECASE),
            'amount': re.compile(r'(?:Rs\.?|₹|INR)\s*(\d+(?:,\d{3})*(?:\.\d{2})?)|(\d+(?:,\d{3})*(?:\.\d{2})?)\s*(?:Rs\.?|₹|INR)', re.IGNORECASE),
            'percentage': re.compile(r'(\d+(?:\.\d+)?)\s*%'),
            'date': re.compile(r'\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b|\b\d{4}[-/]\d{1,2}[-/]\d{1,2}\b'),
            'email': re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
            'phone': re.compile(r'(?:\+91|0)?[\s-]?\d{10}|\d{3}[-\s]?\d{3}[-\s]?\d{4}'),
            'pincode': re.compile(r'\b\d{6}\b'),
        }
        
        # GST and TDS rate patterns
        self.gst_rates = [0, 5, 12, 18, 28]
        self.tds_rates = [0, 1, 2, 5, 10, 20]
        
        # Document type keywords
        self.document_keywords = {
            'Invoice': ['invoice', 'bill', 'proforma', 'tax invoice', 'commercial invoice'],
            'Service_Bill': ['service', 'professional fee', 'consulting', 'advisory'],
            'Rental_Agreement': ['rent', 'lease', 'rental', 'tenancy'],
            'Utility_Bill': ['electricity', 'water', 'utility', 'telephone', 'internet'],
            'Travel_Receipt': ['travel', 'hotel', 'flight', 'transport', 'accommodation']
        }
    
    def extract_pan(self, text: str) -> List[str]:
        """Extract PAN numbers"""
        return list(set(self.patterns['pan'].findall(text)))
    
    def extract_gstin(self, text: str) -> List[str]:
        """Extract GSTIN numbers"""
        return list(set(self.patterns['gstin'].findall(text)))
    
    def extract_invoice_numbers(self, text: str) -> List[str]:
        """Extract invoice/bill numbers"""
        matches = self.patterns['invoice_number'].findall(text)
        return list(set(matches))
    
    def extract_amounts(self, text: str) -> List[float]:
        """Extract monetary amounts"""
        amounts = []
        matches = self.patterns['amount'].findall(text)
        
        for match in matches:
            # match is a tuple, get the non-empty group
            amount_str = match[0] if match[0] else match[1]
            # Remove commas and convert to float
            try:
                amount = float(amount_str.replace(',', ''))
                amounts.append(amount)
            except:
                continue
        
        return amounts
    
    def extract_percentages(self, text: str) -> List[float]:
        """Extract percentage values"""
        percentages = []
        matches = self.patterns['percentage'].findall(text)
        
        for match in matches:
            try:
                percentages.append(float(match))
            except:
                continue
        
        return percentages
    
    def extract_dates(self, text: str) -> List[datetime]:
        """Extract and parse dates"""
        dates = []
        date_strings = self.patterns['date'].findall(text)
        
        for date_str in date_strings:
            try:
                parsed_date = date_parser.parse(date_str, fuzzy=False)
                dates.append(parsed_date)
            except:
                continue
        
        return dates
    
    def extract_emails(self, text: str) -> List[str]:
        """Extract email addresses"""
        return list(set(self.patterns['email'].findall(text)))
    
    def extract_phone_numbers(self, text: str) -> List[str]:
        """Extract phone numbers"""
        phones = self.patterns['phone'].findall(text)
        # Clean up phone numbers
        cleaned = []
        for phone in phones:
            # Remove spaces and dashes
            phone_clean = re.sub(r'[\s-]', '', phone)
            # Remove leading 0 or +91
            phone_clean = re.sub(r'^(\+91|0)', '', phone_clean)
            if len(phone_clean) == 10:
                cleaned.append(phone_clean)
        
        return list(set(cleaned))
    
    def extract_pincodes(self, text: str) -> List[str]:
        """Extract Indian PIN codes"""
        return list(set(self.patterns['pincode'].findall(text)))
    
    def identify_gst_rate(self, text: str) -> Optional[float]:
        """Identify GST rate from text"""
        percentages = self.extract_percentages(text)
        
        # Look for GST-specific mentions
        gst_pattern = re.compile(r'GST\s*(?:@|:)?\s*(\d+(?:\.\d+)?)\s*%', re.IGNORECASE)
        gst_matches = gst_pattern.findall(text)
        
        if gst_matches:
            try:
                rate = float(gst_matches[0])
                if rate in self.gst_rates:
                    return rate
            except:
                pass
        
        # Check if any extracted percentage matches valid GST rates
        for pct in percentages:
            if pct in self.gst_rates:
                return pct
        
        return None
    
    def identify_tds_rate(self, text: str) -> Optional[float]:
        """Identify TDS rate from text"""
        percentages = self.extract_percentages(text)
        
        # Look for TDS-specific mentions
        tds_pattern = re.compile(r'TDS\s*(?:@|:)?\s*(\d+(?:\.\d+)?)\s*%', re.IGNORECASE)
        tds_matches = tds_pattern.findall(text)
        
        if tds_matches:
            try:
                rate = float(tds_matches[0])
                if rate in self.tds_rates:
                    return rate
            except:
                pass
        
        # Check if any extracted percentage matches valid TDS rates
        for pct in percentages:
            if pct in self.tds_rates:
                return pct
        
        return None
    
    def classify_document_type(self, text: str) -> str:
        """Classify document type based on keywords"""
        text_lower = text.lower()
        
        scores = {}
        for doc_type, keywords in self.document_keywords.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            scores[doc_type] = score
        
        # Return type with highest score, or 'Unknown' if no matches
        if max(scores.values()) > 0:
            return max(scores, key=scores.get)
        return 'Unknown'
    
    def extract_entities_with_spacy(self, text: str) -> Dict[str, List[str]]:
        """Extract named entities using spaCy"""
        if not self.use_spacy or self.nlp is None:
            return {}
        
        doc = self.nlp(text)
        
        entities = {
            'PERSON': [],
            'ORG': [],
            'GPE': [],  # Geopolitical entity (cities, countries)
            'MONEY': [],
            'DATE': [],
            'CARDINAL': []  # Numerical values
        }
        
        for ent in doc.ents:
            if ent.label_ in entities:
                entities[ent.label_].append(ent.text)
        
        # Remove duplicates
        for key in entities:
            entities[key] = list(set(entities[key]))
        
        return entities
    
    def extract_all_entities(self, text: str) -> Dict[str, any]:
        """
        Extract all possible entities from text
        
        Args:
            text (str): Input text
            
        Returns:
            Dict containing all extracted entities
        """
        result = {
            'pan_numbers': self.extract_pan(text),
            'gstin_numbers': self.extract_gstin(text),
            'invoice_numbers': self.extract_invoice_numbers(text),
            'amounts': self.extract_amounts(text),
            'percentages': self.extract_percentages(text),
            'dates': [d.strftime('%Y-%m-%d') for d in self.extract_dates(text)],
            'emails': self.extract_emails(text),
            'phone_numbers': self.extract_phone_numbers(text),
            'pincodes': self.extract_pincodes(text),
            'gst_rate': self.identify_gst_rate(text),
            'tds_rate': self.identify_tds_rate(text),
            'document_type': self.classify_document_type(text)
        }
        
        # Add spaCy entities if available
        if self.use_spacy and self.nlp:
            result['named_entities'] = self.extract_entities_with_spacy(text)
        
        # Add summary statistics
        result['summary'] = {
            'total_entities_found': sum(len(v) if isinstance(v, list) else (1 if v else 0) 
                                       for v in result.values() if not isinstance(v, dict)),
            'has_financial_info': bool(result['amounts'] or result['percentages']),
            'has_identification': bool(result['pan_numbers'] or result['gstin_numbers']),
            'has_contact_info': bool(result['emails'] or result['phone_numbers']),
        }
        
        return result
    
    def process_ocr_output(self, ocr_result: Dict[str, any]) -> Dict[str, any]:
        """
        Process OCR output and extract entities
        
        Args:
            ocr_result (Dict): Output from OCR processor
            
        Returns:
            Dict containing extracted entities and metadata
        """
        if ocr_result['status'] != 'success':
            return {
                'status': 'failed',
                'error': ocr_result.get('error', 'OCR failed'),
                'entities': {}
            }
        
        text = ocr_result['text']
        entities = self.extract_all_entities(text)
        
        return {
            'status': 'success',
            'source_file': ocr_result['file_path'],
            'ocr_confidence': ocr_result['confidence'],
            'entities': entities,
            'original_text': text
        }
    
    def create_structured_record(self, entities: Dict[str, any]) -> Dict[str, any]:
        """
        Create a structured financial record from extracted entities
        
        Args:
            entities (Dict): Extracted entities
            
        Returns:
            Dict representing a structured transaction record
        """
        # Get primary values (first occurrence)
        record = {
            'PAN': entities['pan_numbers'][0] if entities['pan_numbers'] else None,
            'GSTIN': entities['gstin_numbers'][0] if entities['gstin_numbers'] else None,
            'Invoice_Number': entities['invoice_numbers'][0] if entities['invoice_numbers'] else None,
            'Transaction_Date': entities['dates'][0] if entities['dates'] else None,
            'GST_Rate_%': entities['gst_rate'] if entities['gst_rate'] else 0,
            'TDS_Rate_%': entities['tds_rate'] if entities['tds_rate'] else 0,
            'Document_Type': entities['document_type'],
            'Email': entities['emails'][0] if entities['emails'] else None,
            'Phone': entities['phone_numbers'][0] if entities['phone_numbers'] else None,
            'Pincode': entities['pincodes'][0] if entities['pincodes'] else None,
        }
        
        # Handle amounts - try to identify transaction amount, GST, TDS
        amounts = entities['amounts']
        if amounts:
            amounts_sorted = sorted(amounts, reverse=True)
            
            if len(amounts_sorted) >= 1:
                record['Transaction_Amount'] = amounts_sorted[0]
            
            if len(amounts_sorted) >= 2:
                record['GST_Amount'] = amounts_sorted[1]
            
            if len(amounts_sorted) >= 3:
                record['TDS_Amount'] = amounts_sorted[2]
        
        return record
    
    def batch_extract(self, texts: List[str]) -> List[Dict[str, any]]:
        """
        Extract entities from multiple texts
        
        Args:
            texts (List[str]): List of text documents
            
        Returns:
            List of extraction results
        """
        results = []
        
        print(f"\nExtracting entities from {len(texts)} documents...")
        
        for idx, text in enumerate(texts, 1):
            print(f"Processing document {idx}/{len(texts)}", end='\r')
            entities = self.extract_all_entities(text)
            results.append(entities)
        
        print(f"\nExtraction complete!")
        
        return results
    
    def export_to_dataframe(self, extraction_results: List[Dict[str, any]]) -> pd.DataFrame:
        """
        Convert extraction results to pandas DataFrame
        
        Args:
            extraction_results (List): List of extraction results
            
        Returns:
            pd.DataFrame with structured data
        """
        records = []
        
        for result in extraction_results:
            if 'entities' in result:
                entities = result['entities']
            else:
                entities = result
            
            record = self.create_structured_record(entities)
            records.append(record)
        
        df = pd.DataFrame(records)
        return df


def main():
    """Main execution function for testing"""
    # Initialize NLP extractor
    extractor = NLPExtractor(use_spacy=True)
    
    # Sample text for testing
    sample_text = """
    TAX INVOICE
    Invoice No: INV-2023-1234
    Date: 15/03/2023
    
    From:
    ABC Corporation Pvt Ltd
    GSTIN: 27AABCU9603R1ZX
    PAN: AABCU9603R
    Email: info@abc.com
    Phone: 9876543210
    Address: Mumbai - 400001
    
    Bill To:
    XYZ Enterprises
    GSTIN: 29AABCT1332L1ZC
    
    Description: Professional Services
    Amount: Rs. 100,000.00
    GST @ 18%: Rs. 18,000.00
    TDS @ 10%: Rs. 10,000.00
    Net Amount: Rs. 108,000.00
    """
    
    print("="*60)
    print("NLP ENTITY EXTRACTION TEST")
    print("="*60)
    
    # Extract entities
    entities = extractor.extract_all_entities(sample_text)
    
    print("\nExtracted Entities:")
    print("-"*60)
    for key, value in entities.items():
        if key != 'summary' and key != 'named_entities':
            print(f"{key:20s}: {value}")
    
    print("\nSummary:")
    print("-"*60)
    for key, value in entities['summary'].items():
        print(f"{key:25s}: {value}")
    
    # Create structured record
    print("\n" + "="*60)
    print("STRUCTURED RECORD")
    print("="*60)
    record = extractor.create_structured_record(entities)
    for key, value in record.items():
        print(f"{key:20s}: {value}")


if __name__ == "__main__":
    main()
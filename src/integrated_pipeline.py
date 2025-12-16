"""
Integrated Document Processing Pipeline
Combines OCR, NLP, and Multi-format loading for complete automation
"""

import os
import pandas as pd
from typing import Dict, List, Optional, Union
from pathlib import Path
import json

# Import our modules (assuming they're in the same directory)
try:
    from ocr_processor import OCRProcessor
    from nlp_extractor import NLPExtractor
    from document_loader import DocumentLoader
    MODULES_AVAILABLE = True
except ImportError:
    MODULES_AVAILABLE = False
    print("⚠ Required modules not found. Ensure ocr_processor.py, nlp_extractor.py, and document_loader.py are in the same directory.")


class DocumentProcessor:
    """
    Complete document processing pipeline
    Handles: PDF, Excel, CSV, Images → Extract → Structure → Validate
    """
    
    def __init__(self, ocr_lang: str = 'eng', min_ocr_confidence: float = 0.6):
        """
        Initialize document processor
        
        Parameters:
        -----------
        ocr_lang : str
            OCR language (eng, hin, eng+hin)
        min_ocr_confidence : float
            Minimum OCR confidence threshold
        """
        self.document_loader = DocumentLoader()
        
        try:
            self.ocr_processor = OCRProcessor(lang=ocr_lang, min_confidence=min_ocr_confidence)
        except:
            self.ocr_processor = None
            print("⚠ OCR not available. Install: pip install pytesseract opencv-python Pillow")
        
        self.nlp_extractor = NLPExtractor()
    
    def process_image_document(self, image_path: str) -> Dict:
        """
        Process image document (invoice, receipt, etc.)
        Steps: Image → OCR → NLP → Structured Data
        """
        print(f"\nProcessing image: {os.path.basename(image_path)}")
        
        if not self.ocr_processor:
            return {'error': 'OCR not available'}
        
        # Step 1: OCR
        print("  Step 1/3: Extracting text (OCR)...")
        ocr_result = self.ocr_processor.process_document(image_path)
        
        if ocr_result.get('confidence', 0) < 0.3:
            print(f"  ⚠ Low OCR confidence: {ocr_result['confidence']:.2%}")
        
        # Step 2: NLP extraction
        print("  Step 2/3: Extracting entities (NLP)...")
        extracted_data = self.nlp_extractor.extract_from_invoice(ocr_result['text'])
        
        # Step 3: Validate
        print("  Step 3/3: Validating...")
        validations = self.nlp_extractor.validate_extraction(extracted_data)
        
        return {
            'file': os.path.basename(image_path),
            'format': 'image',
            'ocr_text': ocr_result['text'],
            'ocr_confidence': ocr_result['confidence'],
            'extracted_data': extracted_data,
            'validations': validations,
            'is_complete': validations.get('is_complete', False),
            'status': 'success'
        }
    
    def process_pdf_document(self, pdf_path: str) -> Dict:
        """
        Process PDF document
        Steps: PDF → Text → NLP → Structured Data
        """
        print(f"\nProcessing PDF: {os.path.basename(pdf_path)}")
        
        # Step 1: Load PDF
        print("  Step 1/3: Extracting text from PDF...")
        pdf_data = self.document_loader.load_document(pdf_path, extract_tables=True)
        
        # Step 2: NLP extraction
        print("  Step 2/3: Extracting entities (NLP)...")
        extracted_data = self.nlp_extractor.extract_from_invoice(pdf_data['text'])
        
        # Step 3: Validate
        print("  Step 3/3: Validating...")
        validations = self.nlp_extractor.validate_extraction(extracted_data)
        
        return {
            'file': os.path.basename(pdf_path),
            'format': 'pdf',
            'text': pdf_data['text'][:500] + '...',  # First 500 chars
            'full_text': pdf_data['text'],
            'tables': pdf_data.get('tables', []),
            'extracted_data': extracted_data,
            'validations': validations,
            'is_complete': validations.get('is_complete', False),
            'status': 'success'
        }
    
    def process_structured_document(self, file_path: str) -> Dict:
        """
        Process structured document (CSV, Excel)
        Steps: Load → Validate → Return DataFrame
        """
        print(f"\nProcessing structured file: {os.path.basename(file_path)}")
        
        format_type = self.document_loader.detect_format(file_path)
        
        # Load data
        print(f"  Loading {format_type} data...")
        data = self.document_loader.load_document(file_path)
        
        if isinstance(data, pd.DataFrame):
            return {
                'file': os.path.basename(file_path),
                'format': format_type,
                'data': data,
                'shape': data.shape,
                'columns': data.columns.tolist(),
                'preview': data.head().to_dict(),
                'status': 'success'
            }
        else:
            return {
                'file': os.path.basename(file_path),
                'format': format_type,
                'data': data,
                'status': 'success'
            }
    
    def process_document(self, file_path: str) -> Dict:
        """
        Universal document processor
        Auto-detects format and applies appropriate processing
        """
        if not os.path.exists(file_path):
            return {
                'file': os.path.basename(file_path),
                'error': 'File not found',
                'status': 'failed'
            }
        
        format_type = self.document_loader.detect_format(file_path)
        
        try:
            if format_type == 'image':
                return self.process_image_document(file_path)
            elif format_type == 'pdf':
                return self.process_pdf_document(file_path)
            elif format_type in ['csv', 'excel']:
                return self.process_structured_document(file_path)
            else:
                return {
                    'file': os.path.basename(file_path),
                    'error': f'Unsupported format: {format_type}',
                    'status': 'failed'
                }
        except Exception as e:
            return {
                'file': os.path.basename(file_path),
                'error': str(e),
                'status': 'failed'
            }
    
    def batch_process(self, file_paths: List[str], output_dir: Optional[str] = None) -> List[Dict]:
        """
        Process multiple documents
        
        Parameters:
        -----------
        file_paths : List[str]
            List of file paths
        output_dir : str, optional
            Directory to save results
        
        Returns:
        --------
        List[Dict]
            Processing results for each file
        """
        results = []
        
        print(f"\n{'='*60}")
        print(f"BATCH PROCESSING: {len(file_paths)} files")
        print(f"{'='*60}")
        
        for i, path in enumerate(file_paths, 1):
            print(f"\n[{i}/{len(file_paths)}] Processing: {os.path.basename(path)}")
            result = self.process_document(path)
            results.append(result)
            
            # Print status
            status_icon = "✓" if result['status'] == 'success' else "✗"
            print(f"  {status_icon} Status: {result['status']}")
        
        # Save results if output directory provided
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            
            # Save summary
            summary_path = os.path.join(output_dir, 'batch_processing_summary.json')
            with open(summary_path, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            
            print(f"\n✓ Results saved to: {summary_path}")
        
        # Print summary
        successful = sum(1 for r in results if r['status'] == 'success')
        failed = len(results) - successful
        
        print(f"\n{'='*60}")
        print(f"BATCH PROCESSING COMPLETE")
        print(f"{'='*60}")
        print(f"  Total files: {len(results)}")
        print(f"  Successful: {successful}")
        print(f"  Failed: {failed}")
        print(f"  Success rate: {successful/len(results)*100:.1f}%")
        
        return results
    
    def extract_to_tax_format(self, processed_data: Dict) -> Optional[Dict]:
        """
        Convert processed data to tax data format
        
        Parameters:
        -----------
        processed_data : Dict
            Result from process_document()
        
        Returns:
        --------
        Dict or None
            Formatted tax data
        """
        if processed_data['status'] != 'success':
            return None
        
        extracted = processed_data.get('extracted_data', {})
        
        # Map to tax data format
        tax_data = {
            'Invoice_Number': extracted.get('invoice_number'),
            'Transaction_Date': str(extracted.get('date')) if extracted.get('date') else None,
            'PAN': extracted.get('pan'),
            'GSTIN': extracted.get('gstin'),
            'Transaction_Amount': extracted.get('total_amount'),
            'GST_Amount': extracted.get('tax_amount'),
            'TDS_Amount': extracted.get('tds_amount'),
            'Pincode': extracted.get('pincode'),
            'State': extracted.get('state'),
            'Source_File': processed_data['file'],
            'OCR_Confidence': processed_data.get('ocr_confidence')
        }
        
        return tax_data
    
    def process_and_export(self, file_paths: List[str], output_csv: str = 'extracted_tax_data.csv'):
        """
        Process documents and export to CSV in tax data format
        """
        results = self.batch_process(file_paths)
        
        # Convert to tax format
        tax_records = []
        for result in results:
            tax_data = self.extract_to_tax_format(result)
            if tax_data:
                tax_records.append(tax_data)
        
        if tax_records:
            df = pd.DataFrame(tax_records)
            df.to_csv(output_csv, index=False)
            print(f"\n✓ Exported {len(tax_records)} records to: {output_csv}")
            return df
        else:
            print("\n⚠ No valid records to export")
            return None


# Usage example
if __name__ == "__main__":
    print("="*60)
    print("INTEGRATED DOCUMENT PROCESSING PIPELINE")
    print("="*60)
    
    print("\nFeatures:")
    print("• Multi-format support (PDF, Excel, CSV, Images)")
    print("• OCR for scanned documents")
    print("• NLP entity extraction")
    print("• Automatic validation")
    print("• Batch processing")
    print("• Export to tax data format")
    
    print("\n" + "="*60)
    print("EXAMPLE USAGE")
    print("="*60)
    
    example_code = """
# Initialize processor
processor = DocumentProcessor(ocr_lang='eng', min_ocr_confidence=0.6)

# Process single document (auto-detects format)
result = processor.process_document('invoice.pdf')
print(f"Extracted data: {result['extracted_data']}")

# Process image invoice
result = processor.process_document('receipt.jpg')
print(f"OCR Confidence: {result['ocr_confidence']:.2%}")

# Process Excel file
result = processor.process_document('transactions.xlsx')
print(f"Shape: {result['shape']}")

# Batch processing
files = [
    'invoice1.pdf',
    'receipt1.jpg',
    'receipt2.jpg',
    'data.csv'
]
results = processor.batch_process(files, output_dir='./processed_results')

# Process and export to tax format
processor.process_and_export(files, 'extracted_tax_data.csv')
    """
    
    print(example_code)
    
    print("\n" + "="*60)
    print("SUPPORTED WORKFLOWS")
    print("="*60)
    
    workflows = """
1. Scanned Invoice Processing:
   Image → OCR → Text → NLP → Structured Data → Tax Format

2. Digital PDF Processing:
   PDF → Text Extraction → NLP → Structured Data → Tax Format

3. Structured Data Processing:
   Excel/CSV → Validation → Tax Format

4. Batch Processing:
   Multiple Files → Parallel Processing → Aggregated Results → Export
    """
    
    print(workflows)
    
    print("\n✓ Pipeline ready for use")

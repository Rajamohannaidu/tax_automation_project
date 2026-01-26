"""
Example Usage Script
Demonstrates all new modules: OCR, NLP, Document Loader, and Integrated Pipeline
"""

import os
import sys

def print_section(title):
    """Print a formatted section header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")


def example_ocr_processing():
    """Demonstrate OCR processing capabilities"""
    print_section("EXAMPLE 1: OCR PROCESSING")
    
    from ocr_processing import OCRProcessor
    
    # Initialize OCR processor
    ocr = OCRProcessor()
    
    print("OCR Processor Capabilities:")
    print("  ✓ Extract text from scanned documents")
    print("  ✓ Process PDF files (multi-page)")
    print("  ✓ Support for JPG, PNG, TIFF, BMP formats")
    print("  ✓ Image preprocessing (denoising, deskewing)")
    print("  ✓ Confidence scoring\n")
    
    # Example with sample text (simulation)
    sample_text = """
    This is a simulated OCR output from a scanned invoice.
    
    Invoice Number: INV-2023-5678
    Date: 15-03-2023
    Amount: Rs. 50,000.00
    GST @ 18%: Rs. 9,000.00
    """
    
    print("Sample OCR Output:")
    print("-" * 70)
    print(sample_text)
    print("-" * 70)
    
    print("\n✓ OCR Module Ready")
    print("  Usage: ocr = OCRProcessor()")
    print("         result = ocr.process_document('file.pdf')")


def example_nlp_extraction():
    """Demonstrate NLP entity extraction"""
    print_section("EXAMPLE 2: NLP ENTITY EXTRACTION")
    
    from nlp_extraction import NLPExtractor
    
    # Initialize NLP extractor
    extractor = NLPExtractor(use_spacy=False)  # Works without spaCy
    
    print("NLP Extractor Capabilities:")
    print("  ✓ Extract PAN numbers")
    print("  ✓ Extract GSTIN")
    print("  ✓ Extract invoice numbers")
    print("  ✓ Extract monetary amounts")
    print("  ✓ Extract tax rates (GST, TDS)")
    print("  ✓ Extract dates, emails, phone numbers")
    print("  ✓ Classify document types\n")
    
    # Sample invoice text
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
    
    Description: Professional Services
    Amount: Rs. 100,000.00
    GST @ 18%: Rs. 18,000.00
    TDS @ 10%: Rs. 10,000.00
    """
    
    print("Processing sample invoice text...")
    entities = extractor.extract_all_entities(sample_text)
    
    print("\nExtracted Entities:")
    print("-" * 70)
    print(f"  PAN Numbers:      {entities['pan_numbers']}")
    print(f"  GSTIN:            {entities['gstin_numbers']}")
    print(f"  Invoice Numbers:  {entities['invoice_numbers']}")
    print(f"  Amounts:          {entities['amounts']}")
    print(f"  GST Rate:         {entities['gst_rate']}%")
    print(f"  TDS Rate:         {entities['tds_rate']}%")
    print(f"  Document Type:    {entities['document_type']}")
    print("-" * 70)
    
    print("\n✓ NLP Extraction Complete")
    print(f"  Total entities found: {entities['summary']['total_entities_found']}")


def example_document_loader():
    """Demonstrate multi-format document loading"""
    print_section("EXAMPLE 3: MULTI-FORMAT DOCUMENT LOADER")
    
    from document_loader import DocumentLoader
    
    # Initialize loader
    loader = DocumentLoader()
    
    print("Document Loader Capabilities:")
    print("  ✓ Load CSV files")
    print("  ✓ Load Excel files (.xlsx, .xls)")
    print("  ✓ Load JSON files")
    print("  ✓ Load PDF files (with OCR)")
    print("  ✓ Load image files (with OCR)")
    print("  ✓ Process entire directories")
    print("  ✓ Combine multiple files\n")
    
    print("Supported Formats:")
    for format_type, extensions in loader.supported_formats.items():
        print(f"  {format_type:12s}: {', '.join(extensions)}")
    
    print("\n✓ Document Loader Ready")
    print("  Usage: loader = DocumentLoader()")
    print("         result = loader.load_document('file.csv')")
    print("         result = loader.load_directory('documents/')")


def example_integrated_pipeline():
    """Demonstrate integrated pipeline"""
    print_section("EXAMPLE 4: INTEGRATED PIPELINE")
    
    print("Integrated Pipeline Components:")
    print("-" * 70)
    print("  1. Document Ingestion")
    print("     → Load from CSV, Excel, PDF, or images")
    print("     → Apply OCR for scanned documents")
    print("     → Extract entities using NLP\n")
    
    print("  2. Data Preprocessing")
    print("     → Clean and validate data")
    print("     → Handle missing values")
    print("     → Engineer financial features\n")
    
    print("  3. Document Classification")
    print("     → Classify into document types")
    print("     → Use ML models (RF, GB, LR)\n")
    
    print("  4. Compliance Validation")
    print("     → Apply 6 rule-based checks")
    print("     → Validate GST, TDS, amounts")
    print("     → Generate compliance flags\n")
    
    print("  5. Anomaly Detection")
    print("     → Use Isolation Forest")
    print("     → Detect unusual transactions")
    print("     → Calculate anomaly scores\n")
    
    print("  6. Report Generation")
    print("     → Create summary reports")
    print("     → Generate compliance reports")
    print("     → Export filing templates\n")
    
    print("-" * 70)
    print("\n✓ Pipeline Ready")
    print("  Usage: python integrated_pipeline.py <input_file_or_directory>")
    print("  Example: python integrated_pipeline.py data/tax_data.csv")


def example_workflow():
    """Show complete workflow example"""
    print_section("EXAMPLE 5: COMPLETE WORKFLOW")
    
    print("Step-by-Step Workflow:")
    print("-" * 70)
    
    print("\n1. DOCUMENT INGESTION")
    print("   Documents → Document Loader → OCR → NLP Extraction")
    print("   └─ Supports: CSV, Excel, PDF, Images")
    
    print("\n2. DATA PROCESSING")
    print("   Raw Data → Preprocessing → Feature Engineering")
    print("   └─ Creates: Financial ratios, temporal features")
    
    print("\n3. CLASSIFICATION")
    print("   Processed Data → ML Models → Document Types")
    print("   └─ Types: Invoice, Service Bill, Rental, Utility, Travel")
    
    print("\n4. VALIDATION")
    print("   Classified Data → Rule Engine → Compliance Flags")
    print("   └─ Checks: GST, TDS, Amounts, Dates")
    
    print("\n5. ANOMALY DETECTION")
    print("   Validated Data → Isolation Forest → Anomaly Flags")
    print("   └─ Detects: Unusual patterns, outliers")
    
    print("\n6. REPORTING")
    print("   Final Data → Report Generator → Tax Reports")
    print("   └─ Outputs: PDF, Excel, CSV")
    
    print("\n" + "-" * 70)


def show_file_structure():
    """Display expected file structure"""
    print_section("PROJECT FILE STRUCTURE")
    
    structure = """
tax-automation-system/
│
├── src/                              # Source modules
│   ├── data_preprocessing.py         
│   ├── document_classification.py    
│   ├── compliance_validation.py      
│   ├── tax_filing_automation.py      
│   ├── ocr_processing.py            ✨ NEW
│   ├── nlp_extraction.py            ✨ NEW
│   ├── document_loader.py           ✨ NEW
│   └── integrated_pipeline.py       ✨ NEW
│
├── app.py                           # Streamlit dashboard
├── main.py                          # CLI execution
├── requirements.txt                 # Dependencies
├── setup.sh                         # Installation script
└── README.md                        # Documentation

Example Commands:
─────────────────────────────────────────────────────────────

# Install dependencies
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# Run complete pipeline
python integrated_pipeline.py data/tax_data.csv

# Run on directory of documents
python integrated_pipeline.py data/documents/

# Test individual modules
python ocr_processing.py document.pdf
python nlp_extraction.py
python document_loader.py data/

# Launch dashboard
streamlit run app.py
"""
    
    print(structure)


def main():
    """Main function"""
    print("\n" + "="*70)
    print("  TAX AUTOMATION SYSTEM - MODULE DEMONSTRATIONS")
    print("  AI-Driven Data Compliance & Filing")
    print("="*70)
    
    # Run all examples
    example_ocr_processing()
    example_nlp_extraction()
    example_document_loader()
    example_integrated_pipeline()
    example_workflow()
    show_file_structure()
    
    print("\n" + "="*70)
    print("  ALL MODULES DEMONSTRATED SUCCESSFULLY")
    print("="*70 + "\n")
    
    print("Next Steps:")
    print("  1. Review the examples above")
    print("  2. Install dependencies: pip install -r requirements.txt")
    print("  3. Run integrated pipeline: python integrated_pipeline.py <input>")
    print("  4. Launch dashboard: streamlit run app.py")
    print("\nFor detailed documentation, see README.md\n")


if __name__ == "__main__":
    main()
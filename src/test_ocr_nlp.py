"""
Test Script for OCR Processing and NLP Extraction
Demonstrates the complete workflow with sample documents
"""

import os
import sys

def print_header(title):
    """Print formatted header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")


def test_ocr_on_pdf():
    """Test OCR processing on PDF"""
    print_header("TEST 1: OCR Processing on PDF")
    
    try:
        from ocr_processing import OCRProcessor
        
        # Check if sample file exists
        pdf_file = "sample_invoice.pdf"
        if not os.path.exists(pdf_file):
            print(f"✗ Sample file not found: {pdf_file}")
            print("  Please ensure sample_invoice.pdf is in the same directory")
            return False
        
        print(f"Processing: {pdf_file}")
        print("-" * 70)
        
        # Initialize OCR processor
        ocr = OCRProcessor()
        
        # Process the PDF
        result = ocr.process_document(pdf_file, preprocess=True, deskew=True)
        
        if result['status'] == 'success':
            print(f"\n✓ OCR Extraction Successful!")
            print(f"  Confidence Score: {result['confidence']:.2f}%")
            print(f"  Word Count: {result['word_count']}")
            print(f"  Character Count: {result['char_count']}")
            
            if 'page_count' in result:
                print(f"  Pages Processed: {result['page_count']}")
            
            print(f"\n{'='*70}")
            print("EXTRACTED TEXT (First 500 characters):")
            print("="*70)
            print(result['text'][:500])
            print("...")
            print("="*70)
            
            return result
        else:
            print(f"\n✗ OCR Failed: {result.get('error', 'Unknown error')}")
            return False
            
    except ImportError as e:
        print(f"✗ Import Error: {e}")
        print("  Please ensure all dependencies are installed:")
        print("  pip install pytesseract opencv-python pdf2image pillow")
        return False
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_ocr_on_image():
    """Test OCR processing on image"""
    print_header("TEST 2: OCR Processing on Image")
    
    try:
        from ocr_processing import OCRProcessor
        
        # Check if sample file exists
        image_file = "sample_invoice_scan.jpg"
        if not os.path.exists(image_file):
            print(f"✗ Sample file not found: {image_file}")
            print("  Please ensure sample_invoice_scan.jpg is in the same directory")
            return False
        
        print(f"Processing: {image_file}")
        print("-" * 70)
        
        # Initialize OCR processor
        ocr = OCRProcessor()
        
        # Process the image
        result = ocr.process_document(image_file, preprocess=True, deskew=True)
        
        if result['status'] == 'success':
            print(f"\n✓ OCR Extraction Successful!")
            print(f"  Confidence Score: {result['confidence']:.2f}%")
            print(f"  Word Count: {result['word_count']}")
            print(f"  Character Count: {result['char_count']}")
            
            print(f"\n{'='*70}")
            print("EXTRACTED TEXT (First 500 characters):")
            print("="*70)
            print(result['text'][:500])
            print("...")
            print("="*70)
            
            return result
        else:
            print(f"\n✗ OCR Failed: {result.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_nlp_extraction(ocr_result):
    """Test NLP extraction on OCR result"""
    print_header("TEST 3: NLP Entity Extraction")
    
    try:
        from nlp_extraction import NLPExtractor
        
        if not ocr_result or ocr_result['status'] != 'success':
            print("✗ No valid OCR result to process")
            return False
        
        print("Extracting financial entities from OCR text...")
        print("-" * 70)
        
        # Initialize NLP extractor
        extractor = NLPExtractor(use_spacy=False)
        
        # Process OCR result
        extraction_result = extractor.process_ocr_output(ocr_result)
        
        if extraction_result['status'] == 'success':
            entities = extraction_result['entities']
            
            print(f"\n✓ Entity Extraction Successful!")
            print(f"  OCR Confidence: {extraction_result['ocr_confidence']:.2f}%")
            print(f"\n{'='*70}")
            print("EXTRACTED ENTITIES:")
            print("="*70)
            
            # Display extracted entities
            print(f"\nIdentification Numbers:")
            print(f"  PAN Numbers:      {entities['pan_numbers']}")
            print(f"  GSTIN Numbers:    {entities['gstin_numbers']}")
            
            print(f"\nDocument Information:")
            print(f"  Invoice Numbers:  {entities['invoice_numbers']}")
            print(f"  Dates:            {entities['dates']}")
            print(f"  Document Type:    {entities['document_type']}")
            
            print(f"\nFinancial Information:")
            print(f"  Amounts Found:    {len(entities['amounts'])} amounts")
            if entities['amounts']:
                print(f"    → {entities['amounts'][:5]}")  # Show first 5
            print(f"  GST Rate:         {entities['gst_rate']}%")
            print(f"  TDS Rate:         {entities['tds_rate']}%")
            
            print(f"\nContact Information:")
            print(f"  Email Addresses:  {entities['emails']}")
            print(f"  Phone Numbers:    {entities['phone_numbers']}")
            print(f"  PIN Codes:        {entities['pincodes']}")
            
            print(f"\n{'='*70}")
            print("EXTRACTION SUMMARY:")
            print("="*70)
            for key, value in entities['summary'].items():
                print(f"  {key:25s}: {value}")
            
            # Create structured record
            print(f"\n{'='*70}")
            print("STRUCTURED RECORD:")
            print("="*70)
            record = extractor.create_structured_record(entities)
            for key, value in record.items():
                print(f"  {key:20s}: {value}")
            
            return extraction_result
        else:
            print(f"\n✗ Extraction Failed: {extraction_result.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_document_loader():
    """Test document loader with multiple formats"""
    print_header("TEST 4: Multi-Format Document Loader")
    
    try:
        from document_loader import DocumentLoader
        
        print("Testing document loader capabilities...")
        print("-" * 70)
        
        # Initialize loader
        loader = DocumentLoader()
        
        print("\nSupported Formats:")
        for format_type, extensions in loader.supported_formats.items():
            print(f"  {format_type:12s}: {', '.join(extensions)}")
        
        # Test PDF loading
        pdf_file = "sample_invoice.pdf"
        if os.path.exists(pdf_file):
            print(f"\nLoading PDF: {pdf_file}")
            result = loader.load_document(pdf_file)
            
            if result['status'] == 'success':
                print(f"  ✓ PDF loaded successfully")
                print(f"  Format: {result['format']}")
                if 'confidence' in result:
                    print(f"  OCR Confidence: {result['confidence']:.2f}%")
                if not result['data'].empty:
                    print(f"  Records extracted: {len(result['data'])}")
        
        # Test image loading
        image_file = "sample_invoice_scan.jpg"
        if os.path.exists(image_file):
            print(f"\nLoading Image: {image_file}")
            result = loader.load_document(image_file)
            
            if result['status'] == 'success':
                print(f"  ✓ Image loaded successfully")
                print(f"  Format: {result['format']}")
                if 'confidence' in result:
                    print(f"  OCR Confidence: {result['confidence']:.2f}%")
                if not result['data'].empty:
                    print(f"  Records extracted: {len(result['data'])}")
        
        print("\n✓ Document Loader Test Complete")
        return True
        
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main test execution"""
    print("\n" + "="*70)
    print("  TAX AUTOMATION SYSTEM - OCR & NLP TESTING")
    print("  Sample Document Processing Demonstration")
    print("="*70)
    
    # Check for sample files
    print("\nChecking for sample files...")
    pdf_exists = os.path.exists("sample_invoice.pdf")
    image_exists = os.path.exists("sample_invoice_scan.jpg")
    
    print(f"  sample_invoice.pdf: {'✓ Found' if pdf_exists else '✗ Not found'}")
    print(f"  sample_invoice_scan.jpg: {'✓ Found' if image_exists else '✗ Not found'}")
    
    if not (pdf_exists or image_exists):
        print("\n✗ No sample files found!")
        print("  Please ensure sample files are in the current directory")
        return
    
    # Run tests
    results = {}
    
    # Test 1: OCR on PDF
    if pdf_exists:
        results['ocr_pdf'] = test_ocr_on_pdf()
    
    # Test 2: OCR on Image
    if image_exists:
        results['ocr_image'] = test_ocr_on_image()
    
    # Test 3: NLP Extraction
    if pdf_exists and results.get('ocr_pdf'):
        results['nlp'] = test_nlp_extraction(results['ocr_pdf'])
    elif image_exists and results.get('ocr_image'):
        results['nlp'] = test_nlp_extraction(results['ocr_image'])
    
    # Test 4: Document Loader
    results['loader'] = test_document_loader()
    
    # Final Summary
    print("\n" + "="*70)
    print("  TEST SUMMARY")
    print("="*70)
    
    total_tests = len(results)
    passed_tests = sum(1 for r in results.values() if r)
    
    print(f"\nTotal Tests: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {total_tests - passed_tests}")
    
    if passed_tests == total_tests:
        print("\n✓ ALL TESTS PASSED!")
    else:
        print(f"\n⚠ {total_tests - passed_tests} test(s) failed")
    
    print("\n" + "="*70)
    print("  TESTING COMPLETE")
    print("="*70 + "\n")
    
    print("Next Steps:")
    print("  1. Review the extracted entities above")
    print("  2. Test with your own documents:")
    print("     python ocr_processing.py your_document.pdf")
    print("  3. Run the integrated pipeline:")
    print("     python integrated_pipeline.py data/documents/")
    print("  4. Launch the dashboard:")
    print("     streamlit run app.py")
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nUnexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
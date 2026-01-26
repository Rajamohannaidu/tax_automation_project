"""
Multi-Format Document Loader Module
Provides unified support for ingesting documents in multiple formats
including CSV, Excel, PDF, and image files
"""

import os
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Union
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')


class DocumentLoader:
    """
    Unified document loading system supporting multiple file formats
    Automatically detects format and applies appropriate parsing strategy
    """
    
    def __init__(self):
        """Initialize the document loader"""
        self.supported_formats = {
            'structured': ['.csv', '.xlsx', '.xls', '.tsv', '.json'],
            'pdf': ['.pdf'],
            'image': ['.jpg', '.jpeg', '.png', '.tiff', '.tif', '.bmp', '.gif']
        }
        
        self.all_formats = []
        for formats in self.supported_formats.values():
            self.all_formats.extend(formats)
        
        # Initialize processors (lazy loading)
        self._ocr_processor = None
        self._nlp_extractor = None
    
    @property
    def ocr_processor(self):
        """Lazy load OCR processor"""
        if self._ocr_processor is None:
            try:
                from ocr_processing import OCRProcessor
                self._ocr_processor = OCRProcessor()
            except Exception as e:
                print(f"Warning: Could not load OCR processor: {e}")
                self._ocr_processor = None
        return self._ocr_processor
    
    @property
    def nlp_extractor(self):
        """Lazy load NLP extractor"""
        if self._nlp_extractor is None:
            try:
                from nlp_extraction import NLPExtractor
                self._nlp_extractor = NLPExtractor(use_spacy=False)  # Fallback without spaCy
            except Exception as e:
                print(f"Warning: Could not load NLP extractor: {e}")
                self._nlp_extractor = None
        return self._nlp_extractor
    
    def detect_format(self, file_path: str) -> str:
        """
        Detect file format based on extension
        
        Args:
            file_path (str): Path to file
            
        Returns:
            str: Format category ('structured', 'pdf', 'image', 'unknown')
        """
        ext = os.path.splitext(file_path)[1].lower()
        
        for format_type, extensions in self.supported_formats.items():
            if ext in extensions:
                return format_type
        
        return 'unknown'
    
    def load_csv(self, file_path: str, **kwargs) -> pd.DataFrame:
        """
        Load CSV file
        
        Args:
            file_path (str): Path to CSV file
            **kwargs: Additional arguments for pd.read_csv
            
        Returns:
            pd.DataFrame
        """
        try:
            # Try different encodings
            encodings = ['utf-8', 'latin1', 'iso-8859-1', 'cp1252']
            
            for encoding in encodings:
                try:
                    df = pd.read_csv(file_path, encoding=encoding, **kwargs)
                    print(f"✓ Loaded CSV: {os.path.basename(file_path)} ({len(df)} records)")
                    return df
                except UnicodeDecodeError:
                    continue
            
            # If all encodings fail, try without specifying encoding
            df = pd.read_csv(file_path, **kwargs)
            print(f"✓ Loaded CSV: {os.path.basename(file_path)} ({len(df)} records)")
            return df
            
        except Exception as e:
            print(f"✗ Error loading CSV {file_path}: {str(e)}")
            return pd.DataFrame()
    
    def load_excel(self, file_path: str, sheet_name: Union[str, int] = 0, 
                   **kwargs) -> pd.DataFrame:
        """
        Load Excel file
        
        Args:
            file_path (str): Path to Excel file
            sheet_name: Sheet name or index
            **kwargs: Additional arguments for pd.read_excel
            
        Returns:
            pd.DataFrame
        """
        try:
            df = pd.read_excel(file_path, sheet_name=sheet_name, **kwargs)
            print(f"✓ Loaded Excel: {os.path.basename(file_path)} ({len(df)} records)")
            return df
        except Exception as e:
            print(f"✗ Error loading Excel {file_path}: {str(e)}")
            return pd.DataFrame()
    
    def load_json(self, file_path: str, **kwargs) -> pd.DataFrame:
        """
        Load JSON file
        
        Args:
            file_path (str): Path to JSON file
            **kwargs: Additional arguments for pd.read_json
            
        Returns:
            pd.DataFrame
        """
        try:
            df = pd.read_json(file_path, **kwargs)
            print(f"✓ Loaded JSON: {os.path.basename(file_path)} ({len(df)} records)")
            return df
        except Exception as e:
            print(f"✗ Error loading JSON {file_path}: {str(e)}")
            return pd.DataFrame()
    
    def load_pdf_with_ocr(self, file_path: str) -> Dict[str, any]:
        """
        Load PDF using OCR and extract entities
        
        Args:
            file_path (str): Path to PDF file
            
        Returns:
            Dict containing extracted data
        """
        if self.ocr_processor is None:
            return {
                'status': 'failed',
                'error': 'OCR processor not available',
                'data': pd.DataFrame()
            }
        
        try:
            # Extract text using OCR
            ocr_result = self.ocr_processor.extract_text_from_pdf(file_path)
            
            if ocr_result['status'] != 'success':
                return {
                    'status': 'failed',
                    'error': ocr_result.get('error', 'OCR failed'),
                    'data': pd.DataFrame()
                }
            
            # Extract entities if NLP extractor is available
            if self.nlp_extractor:
                extraction_result = self.nlp_extractor.process_ocr_output(ocr_result)
                
                if extraction_result['status'] == 'success':
                    # Create structured record
                    record = self.nlp_extractor.create_structured_record(
                        extraction_result['entities']
                    )
                    df = pd.DataFrame([record])
                    
                    print(f"✓ Loaded PDF with OCR: {os.path.basename(file_path)}")
                    
                    return {
                        'status': 'success',
                        'text': ocr_result['text'],
                        'entities': extraction_result['entities'],
                        'data': df,
                        'confidence': ocr_result['confidence']
                    }
            
            # Fallback: just return text
            return {
                'status': 'success',
                'text': ocr_result['text'],
                'data': pd.DataFrame({'text': [ocr_result['text']]}),
                'confidence': ocr_result['confidence']
            }
            
        except Exception as e:
            return {
                'status': 'failed',
                'error': str(e),
                'data': pd.DataFrame()
            }
    
    def load_image_with_ocr(self, file_path: str) -> Dict[str, any]:
        """
        Load image using OCR and extract entities
        
        Args:
            file_path (str): Path to image file
            
        Returns:
            Dict containing extracted data
        """
        if self.ocr_processor is None:
            return {
                'status': 'failed',
                'error': 'OCR processor not available',
                'data': pd.DataFrame()
            }
        
        try:
            # Extract text using OCR
            ocr_result = self.ocr_processor.extract_text_from_image(file_path)
            
            if ocr_result['status'] != 'success':
                return {
                    'status': 'failed',
                    'error': ocr_result.get('error', 'OCR failed'),
                    'data': pd.DataFrame()
                }
            
            # Extract entities if NLP extractor is available
            if self.nlp_extractor:
                extraction_result = self.nlp_extractor.process_ocr_output(ocr_result)
                
                if extraction_result['status'] == 'success':
                    # Create structured record
                    record = self.nlp_extractor.create_structured_record(
                        extraction_result['entities']
                    )
                    df = pd.DataFrame([record])
                    
                    print(f"✓ Loaded image with OCR: {os.path.basename(file_path)}")
                    
                    return {
                        'status': 'success',
                        'text': ocr_result['text'],
                        'entities': extraction_result['entities'],
                        'data': df,
                        'confidence': ocr_result['confidence']
                    }
            
            # Fallback: just return text
            return {
                'status': 'success',
                'text': ocr_result['text'],
                'data': pd.DataFrame({'text': [ocr_result['text']]}),
                'confidence': ocr_result['confidence']
            }
            
        except Exception as e:
            return {
                'status': 'failed',
                'error': str(e),
                'data': pd.DataFrame()
            }
    
    def load_document(self, file_path: str, **kwargs) -> Dict[str, any]:
        """
        Load any supported document format
        
        Args:
            file_path (str): Path to document
            **kwargs: Format-specific arguments
            
        Returns:
            Dict containing loaded data and metadata
        """
        if not os.path.exists(file_path):
            return {
                'status': 'failed',
                'error': 'File not found',
                'format': 'unknown',
                'data': pd.DataFrame()
            }
        
        format_type = self.detect_format(file_path)
        ext = os.path.splitext(file_path)[1].lower()
        
        result = {
            'status': 'success',
            'format': format_type,
            'file_path': file_path,
            'file_name': os.path.basename(file_path)
        }
        
        try:
            if format_type == 'structured':
                if ext == '.csv' or ext == '.tsv':
                    separator = '\t' if ext == '.tsv' else ','
                    df = self.load_csv(file_path, sep=separator, **kwargs)
                    result['data'] = df
                    
                elif ext in ['.xlsx', '.xls']:
                    df = self.load_excel(file_path, **kwargs)
                    result['data'] = df
                    
                elif ext == '.json':
                    df = self.load_json(file_path, **kwargs)
                    result['data'] = df
                
            elif format_type == 'pdf':
                pdf_result = self.load_pdf_with_ocr(file_path)
                result.update(pdf_result)
                
            elif format_type == 'image':
                image_result = self.load_image_with_ocr(file_path)
                result.update(image_result)
                
            else:
                result['status'] = 'failed'
                result['error'] = f'Unsupported format: {ext}'
                result['data'] = pd.DataFrame()
        
        except Exception as e:
            result['status'] = 'failed'
            result['error'] = str(e)
            result['data'] = pd.DataFrame()
        
        return result
    
    def load_multiple_documents(self, file_paths: List[str], 
                               combine: bool = True) -> Dict[str, any]:
        """
        Load multiple documents
        
        Args:
            file_paths (List[str]): List of file paths
            combine (bool): Whether to combine into single DataFrame
            
        Returns:
            Dict containing loaded data
        """
        results = []
        all_dataframes = []
        
        print(f"\n{'='*60}")
        print(f"Loading {len(file_paths)} documents...")
        print(f"{'='*60}\n")
        
        for file_path in file_paths:
            result = self.load_document(file_path)
            results.append(result)
            
            if result['status'] == 'success' and not result['data'].empty:
                # Add source file column
                result['data']['Source_File'] = os.path.basename(file_path)
                all_dataframes.append(result['data'])
        
        # Summary
        successful = sum(1 for r in results if r['status'] == 'success')
        print(f"\n{'='*60}")
        print(f"Loading Summary:")
        print(f"  ✓ Successful: {successful}/{len(file_paths)}")
        print(f"  ✗ Failed: {len(file_paths) - successful}/{len(file_paths)}")
        print(f"{'='*60}\n")
        
        # Combine if requested
        if combine and all_dataframes:
            combined_df = pd.concat(all_dataframes, ignore_index=True, sort=False)
            print(f"Combined dataset: {len(combined_df)} total records")
            
            return {
                'status': 'success',
                'individual_results': results,
                'combined_data': combined_df,
                'total_records': len(combined_df)
            }
        
        return {
            'status': 'success',
            'individual_results': results,
            'dataframes': all_dataframes
        }
    
    def load_directory(self, directory_path: str, 
                      recursive: bool = False,
                      combine: bool = True) -> Dict[str, any]:
        """
        Load all supported documents from a directory
        
        Args:
            directory_path (str): Path to directory
            recursive (bool): Search subdirectories
            combine (bool): Combine into single DataFrame
            
        Returns:
            Dict containing loaded data
        """
        if not os.path.exists(directory_path):
            return {
                'status': 'failed',
                'error': 'Directory not found',
                'data': pd.DataFrame()
            }
        
        # Find all supported files
        file_paths = []
        
        if recursive:
            for root, dirs, files in os.walk(directory_path):
                for file in files:
                    if any(file.lower().endswith(ext) for ext in self.all_formats):
                        file_paths.append(os.path.join(root, file))
        else:
            for file in os.listdir(directory_path):
                file_path = os.path.join(directory_path, file)
                if os.path.isfile(file_path):
                    if any(file.lower().endswith(ext) for ext in self.all_formats):
                        file_paths.append(file_path)
        
        if not file_paths:
            return {
                'status': 'failed',
                'error': 'No supported files found in directory',
                'data': pd.DataFrame()
            }
        
        print(f"Found {len(file_paths)} supported files in directory")
        
        # Load all files
        return self.load_multiple_documents(file_paths, combine=combine)
    
    def save_to_csv(self, data: pd.DataFrame, output_path: str) -> bool:
        """
        Save DataFrame to CSV
        
        Args:
            data (pd.DataFrame): Data to save
            output_path (str): Output file path
            
        Returns:
            bool: Success status
        """
        try:
            data.to_csv(output_path, index=False)
            print(f"✓ Saved to: {output_path}")
            return True
        except Exception as e:
            print(f"✗ Error saving CSV: {str(e)}")
            return False
    
    def save_to_excel(self, data: pd.DataFrame, output_path: str,
                     sheet_name: str = 'Sheet1') -> bool:
        """
        Save DataFrame to Excel
        
        Args:
            data (pd.DataFrame): Data to save
            output_path (str): Output file path
            sheet_name (str): Sheet name
            
        Returns:
            bool: Success status
        """
        try:
            data.to_excel(output_path, sheet_name=sheet_name, index=False)
            print(f"✓ Saved to: {output_path}")
            return True
        except Exception as e:
            print(f"✗ Error saving Excel: {str(e)}")
            return False


def main():
    """Main execution function for testing"""
    import sys
    
    # Initialize document loader
    loader = DocumentLoader()
    
    print("="*60)
    print("MULTI-FORMAT DOCUMENT LOADER")
    print("="*60)
    print(f"\nSupported formats:")
    for format_type, extensions in loader.supported_formats.items():
        print(f"  {format_type:12s}: {', '.join(extensions)}")
    
    # Test with command line argument
    if len(sys.argv) > 1:
        path = sys.argv[1]
        
        if os.path.isfile(path):
            result = loader.load_document(path)
            
            if result['status'] == 'success':
                print(f"\n✓ Successfully loaded: {result['file_name']}")
                print(f"  Format: {result['format']}")
                if not result['data'].empty:
                    print(f"  Records: {len(result['data'])}")
                    print(f"\nPreview:")
                    print(result['data'].head())
            else:
                print(f"\n✗ Failed to load: {result['error']}")
                
        elif os.path.isdir(path):
            result = loader.load_directory(path)
            
            if result['status'] == 'success':
                print(f"\n✓ Successfully loaded directory")
                if 'combined_data' in result:
                    print(f"  Total records: {result['total_records']}")
                    print(f"\nPreview:")
                    print(result['combined_data'].head())
    else:
        print("\nUsage: python document_loader.py <file_or_directory_path>")


if __name__ == "__main__":
    main()
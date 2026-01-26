"""
OCR Processing Module
Extracts textual information from scanned or image-based financial documents
using optical character recognition techniques
"""

import os
import platform
import cv2
import numpy as np
import pytesseract
from PIL import Image
import pdf2image
from typing import Dict, List, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')

# Auto-detect Tesseract installation path for Windows
if platform.system() == 'Windows':
    possible_paths = [
        r'C:\Program Files\Tesseract-OCR\tesseract.exe',
        r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
        os.path.expanduser(r'~\AppData\Local\Programs\Tesseract-OCR\tesseract.exe'),
        r'C:\Users\Public\Tesseract-OCR\tesseract.exe'
    ]
    
    tesseract_found = False
    for path in possible_paths:
        if os.path.exists(path):
            pytesseract.pytesseract.tesseract_cmd = path
            tesseract_found = True
            print(f"✓ Tesseract found at: {path}")
            break
    
    if not tesseract_found:
        print("⚠ Warning: Tesseract not found in common locations.")
        print("Please install Tesseract OCR from:")
        print("https://github.com/UB-Mannheim/tesseract/wiki")
        print("\nOr set the path manually:")
        print("pytesseract.pytesseract.tesseract_cmd = r'C:\\Path\\To\\tesseract.exe'")


class OCRProcessor:
    """
    Comprehensive OCR processing for financial documents
    Handles image preprocessing, text extraction, and quality enhancement
    """
    
    def __init__(self, language='eng', tesseract_config='--psm 6'):
        """
        Initialize the OCR processor
        
        Args:
            language (str): OCR language (default: 'eng' for English)
            tesseract_config (str): Tesseract configuration string
        """
        self.language = language
        self.tesseract_config = tesseract_config
        self.supported_formats = ['.jpg', '.jpeg', '.png', '.tiff', '.bmp', '.pdf']
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image for better OCR accuracy
        
        Args:
            image (np.ndarray): Input image
            
        Returns:
            np.ndarray: Preprocessed image
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        
        # Denoise
        denoised = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
        
        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            denoised, 255, 
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 11, 2
        )
        
        # Morphological operations to remove noise
        kernel = np.ones((1, 1), np.uint8)
        processed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        processed = cv2.morphologyEx(processed, cv2.MORPH_OPEN, kernel)
        
        return processed
    
    def deskew_image(self, image: np.ndarray) -> np.ndarray:
        """
        Correct skew in scanned documents
        
        Args:
            image (np.ndarray): Input image
            
        Returns:
            np.ndarray: Deskewed image
        """
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        
        # Apply threshold
        thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
        
        # Find all white pixels
        coords = np.column_stack(np.where(thresh > 0))
        
        # Find minimum area rectangle
        if len(coords) > 0:
            angle = cv2.minAreaRect(coords)[-1]
            
            # Correct angle
            if angle < -45:
                angle = -(90 + angle)
            else:
                angle = -angle
            
            # Rotate image
            (h, w) = image.shape[:2]
            center = (w // 2, h // 2)
            M = cv2.getRotationMatrix2D(center, angle, 1.0)
            rotated = cv2.warpAffine(
                image, M, (w, h),
                flags=cv2.INTER_CUBIC, 
                borderMode=cv2.BORDER_REPLICATE
            )
            
            return rotated
        
        return image
    
    def extract_text_from_image(self, image_path: str, 
                               preprocess: bool = True,
                               deskew: bool = True) -> Dict[str, any]:
        """
        Extract text from an image file
        
        Args:
            image_path (str): Path to image file
            preprocess (bool): Apply preprocessing
            deskew (bool): Apply deskewing
            
        Returns:
            Dict containing extracted text and metadata
        """
        try:
            # Load image
            image = cv2.imread(image_path)
            
            if image is None:
                # Try with PIL for formats OpenCV might not support
                image = np.array(Image.open(image_path))
                if len(image.shape) == 2:  # Grayscale
                    image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
                elif image.shape[2] == 4:  # RGBA
                    image = cv2.cvtColor(image, cv2.COLOR_RGBA2BGR)
            
            original_image = image.copy()
            
            # Apply deskewing if requested
            if deskew:
                image = self.deskew_image(image)
            
            # Apply preprocessing if requested
            if preprocess:
                processed_image = self.preprocess_image(image)
            else:
                processed_image = image
            
            # Extract text using Tesseract
            text = pytesseract.image_to_string(
                processed_image,
                lang=self.language,
                config=self.tesseract_config
            )
            
            # Get detailed data including confidence scores
            data = pytesseract.image_to_data(
                processed_image,
                lang=self.language,
                config=self.tesseract_config,
                output_type=pytesseract.Output.DICT
            )
            
            # Calculate average confidence
            confidences = [int(conf) for conf in data['conf'] if int(conf) != -1]
            avg_confidence = np.mean(confidences) if confidences else 0
            
            return {
                'text': text.strip(),
                'confidence': avg_confidence,
                'word_count': len(text.split()),
                'char_count': len(text),
                'file_path': image_path,
                'status': 'success',
                'detailed_data': data
            }
            
        except Exception as e:
            return {
                'text': '',
                'confidence': 0,
                'word_count': 0,
                'char_count': 0,
                'file_path': image_path,
                'status': 'failed',
                'error': str(e)
            }
    
    def extract_text_from_pdf(self, pdf_path: str,
                             preprocess: bool = True,
                             deskew: bool = True,
                             dpi: int = 300) -> Dict[str, any]:
        """
        Extract text from PDF file
        
        Args:
            pdf_path (str): Path to PDF file
            preprocess (bool): Apply preprocessing
            deskew (bool): Apply deskewing
            dpi (int): DPI for PDF to image conversion
            
        Returns:
            Dict containing extracted text and metadata
        """
        try:
            # Convert PDF to images
            images = pdf2image.convert_from_path(pdf_path, dpi=dpi)
            
            all_text = []
            all_confidences = []
            
            for page_num, image in enumerate(images, 1):
                # Convert PIL image to numpy array
                img_array = np.array(image)
                
                # Apply deskewing if requested
                if deskew:
                    img_array = self.deskew_image(img_array)
                
                # Apply preprocessing if requested
                if preprocess:
                    processed = self.preprocess_image(img_array)
                else:
                    processed = img_array
                
                # Extract text
                page_text = pytesseract.image_to_string(
                    processed,
                    lang=self.language,
                    config=self.tesseract_config
                )
                
                # Get confidence
                data = pytesseract.image_to_data(
                    processed,
                    lang=self.language,
                    config=self.tesseract_config,
                    output_type=pytesseract.Output.DICT
                )
                
                confidences = [int(conf) for conf in data['conf'] if int(conf) != -1]
                if confidences:
                    all_confidences.extend(confidences)
                
                all_text.append(f"--- Page {page_num} ---\n{page_text}")
            
            combined_text = "\n\n".join(all_text)
            avg_confidence = np.mean(all_confidences) if all_confidences else 0
            
            return {
                'text': combined_text.strip(),
                'confidence': avg_confidence,
                'page_count': len(images),
                'word_count': len(combined_text.split()),
                'char_count': len(combined_text),
                'file_path': pdf_path,
                'status': 'success'
            }
            
        except Exception as e:
            return {
                'text': '',
                'confidence': 0,
                'page_count': 0,
                'word_count': 0,
                'char_count': 0,
                'file_path': pdf_path,
                'status': 'failed',
                'error': str(e)
            }
    
    def process_document(self, file_path: str,
                        preprocess: bool = True,
                        deskew: bool = True) -> Dict[str, any]:
        """
        Process any supported document format
        
        Args:
            file_path (str): Path to document
            preprocess (bool): Apply preprocessing
            deskew (bool): Apply deskewing
            
        Returns:
            Dict containing extracted text and metadata
        """
        if not os.path.exists(file_path):
            return {
                'text': '',
                'confidence': 0,
                'file_path': file_path,
                'status': 'failed',
                'error': 'File not found'
            }
        
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext not in self.supported_formats:
            return {
                'text': '',
                'confidence': 0,
                'file_path': file_path,
                'status': 'failed',
                'error': f'Unsupported format: {file_ext}'
            }
        
        print(f"Processing: {os.path.basename(file_path)}")
        
        if file_ext == '.pdf':
            result = self.extract_text_from_pdf(file_path, preprocess, deskew)
        else:
            result = self.extract_text_from_image(file_path, preprocess, deskew)
        
        return result
    
    def batch_process(self, file_paths: List[str],
                     preprocess: bool = True,
                     deskew: bool = True) -> List[Dict[str, any]]:
        """
        Process multiple documents
        
        Args:
            file_paths (List[str]): List of file paths
            preprocess (bool): Apply preprocessing
            deskew (bool): Apply deskewing
            
        Returns:
            List of results
        """
        results = []
        
        print(f"\nProcessing {len(file_paths)} documents...")
        
        for file_path in file_paths:
            result = self.process_document(file_path, preprocess, deskew)
            results.append(result)
        
        # Summary statistics
        successful = sum(1 for r in results if r['status'] == 'success')
        failed = len(results) - successful
        avg_confidence = np.mean([r['confidence'] for r in results if r['status'] == 'success'])
        
        print(f"\nProcessing Summary:")
        print(f"  ✓ Successful: {successful}/{len(results)}")
        print(f"  ✗ Failed: {failed}/{len(results)}")
        print(f"  📊 Average Confidence: {avg_confidence:.2f}%")
        
        return results
    
    def save_extracted_text(self, result: Dict[str, any], 
                           output_path: str) -> bool:
        """
        Save extracted text to file
        
        Args:
            result (Dict): OCR result
            output_path (str): Output file path
            
        Returns:
            bool: Success status
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(f"Source File: {result['file_path']}\n")
                f.write(f"Confidence: {result['confidence']:.2f}%\n")
                f.write(f"Word Count: {result['word_count']}\n")
                f.write(f"Character Count: {result['char_count']}\n")
                f.write(f"\n{'='*60}\n\n")
                f.write(result['text'])
            
            return True
        except Exception as e:
            print(f"Error saving text: {str(e)}")
            return False


def main():
    """Main execution function for testing"""
    import sys
    
    # Initialize OCR processor
    ocr = OCRProcessor()
    
    # Example usage
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        result = ocr.process_document(file_path)
        
        if result['status'] == 'success':
            print("\n" + "="*60)
            print("OCR EXTRACTION SUCCESSFUL")
            print("="*60)
            print(f"Confidence: {result['confidence']:.2f}%")
            print(f"Word Count: {result['word_count']}")
            print(f"\nExtracted Text:\n{result['text'][:500]}...")
        else:
            print(f"Error: {result.get('error', 'Unknown error')}")
    else:
        print("Usage: python ocr_processing.py <file_path>")
        print("Supported formats: " + ", ".join(ocr.supported_formats))


if __name__ == "__main__":
    main()
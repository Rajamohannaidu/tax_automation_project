"""
OCR Processor Module
Handles optical character recognition for scanned documents
"""

import cv2
import numpy as np
from PIL import Image
import pytesseract
import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import os

@dataclass
class OCRResult:
    """Container for OCR results"""
    text: str
    confidence: float
    bounding_boxes: List[Tuple[int, int, int, int]]
    metadata: Dict

class ImagePreprocessor:
    """Preprocesses images for better OCR accuracy"""
    
    def __init__(self):
        pass
    
    def denoise(self, image: np.ndarray) -> np.ndarray:
        """Remove noise from image"""
        return cv2.fastNlMeansDenoisingColored(image, None, 10, 10, 7, 21)
    
    def deskew(self, image: np.ndarray) -> np.ndarray:
        """Correct skewed images"""
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Detect edges
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        
        # Detect lines
        lines = cv2.HoughLines(edges, 1, np.pi/180, 200)
        
        if lines is not None and len(lines) > 0:
            # Calculate average angle
            angles = []
            for line in lines[:10]:  # Use first 10 lines
                rho, theta = line[0]
                angle = (theta * 180 / np.pi) - 90
                angles.append(angle)
            
            median_angle = np.median(angles)
            
            # Rotate image
            (h, w) = image.shape[:2]
            center = (w // 2, h // 2)
            M = cv2.getRotationMatrix2D(center, median_angle, 1.0)
            rotated = cv2.warpAffine(image, M, (w, h), 
                                     flags=cv2.INTER_CUBIC,
                                     borderMode=cv2.BORDER_REPLICATE)
            return rotated
        
        return image
    
    def enhance_contrast(self, image: np.ndarray) -> np.ndarray:
        """Enhance image contrast"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        enhanced = clahe.apply(gray)
        return cv2.cvtColor(enhanced, cv2.COLOR_GRAY2BGR)
    
    def binarize(self, image: np.ndarray) -> np.ndarray:
        """Convert to binary image (black and white)"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        binary = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 11, 2
        )
        return cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)
    
    def remove_borders(self, image: np.ndarray, border_size: int = 10) -> np.ndarray:
        """Remove borders from image"""
        h, w = image.shape[:2]
        return image[border_size:h-border_size, border_size:w-border_size]
    
    def preprocess(self, image_path: str, 
                   denoise: bool = True,
                   deskew: bool = True,
                   enhance: bool = True,
                   binarize: bool = False) -> np.ndarray:
        """
        Complete preprocessing pipeline
        
        Parameters:
        -----------
        image_path : str
            Path to image file
        denoise : bool
            Apply denoising
        deskew : bool
            Apply deskewing
        enhance : bool
            Enhance contrast
        binarize : bool
            Convert to binary
        
        Returns:
        --------
        np.ndarray
            Preprocessed image
        """
        # Load image
        image = cv2.imread(image_path)
        
        if image is None:
            raise ValueError(f"Could not load image: {image_path}")
        
        # Apply preprocessing steps
        if denoise:
            image = self.denoise(image)
        
        if deskew:
            image = self.deskew(image)
        
        if enhance:
            image = self.enhance_contrast(image)
        
        if binarize:
            image = self.binarize(image)
        
        image = self.remove_borders(image)
        
        return image


class TesseractOCR:
    """Wrapper for Tesseract OCR engine"""
    
    def __init__(self, lang: str = 'eng', config: str = ''):
        """
        Initialize Tesseract OCR
        
        Parameters:
        -----------
        lang : str
            Language code (eng, hin, eng+hin)
        config : str
            Tesseract configuration string
        """
        self.lang = lang
        self.config = config
        
        # Check if Tesseract is installed
        try:
            pytesseract.get_tesseract_version()
        except Exception as e:
            print("⚠ Tesseract not found. Please install:")
            print("  Windows: https://github.com/UB-Mannheim/tesseract/wiki")
            print("  Linux: sudo apt-get install tesseract-ocr")
            print("  Mac: brew install tesseract")
    
    def extract_text(self, image: np.ndarray) -> str:
        """Extract text from image"""
        # Convert OpenCV image to PIL Image
        pil_image = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        
        # Extract text
        text = pytesseract.image_to_string(
            pil_image, 
            lang=self.lang, 
            config=self.config
        )
        
        return text.strip()
    
    def extract_text_with_confidence(self, image: np.ndarray) -> Tuple[str, float]:
        """Extract text with confidence score"""
        pil_image = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        
        # Get detailed data
        data = pytesseract.image_to_data(
            pil_image, 
            lang=self.lang, 
            output_type=pytesseract.Output.DICT
        )
        
        # Calculate average confidence
        confidences = [int(conf) for conf in data['conf'] if conf != '-1']
        avg_confidence = np.mean(confidences) if confidences else 0
        
        # Extract text
        text = ' '.join([data['text'][i] for i in range(len(data['text'])) 
                        if data['conf'][i] != '-1'])
        
        return text.strip(), avg_confidence / 100
    
    def extract_with_boxes(self, image: np.ndarray) -> OCRResult:
        """Extract text with bounding boxes"""
        pil_image = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        
        # Get detailed data
        data = pytesseract.image_to_data(
            pil_image, 
            lang=self.lang, 
            output_type=pytesseract.Output.DICT
        )
        
        # Extract bounding boxes
        boxes = []
        text_parts = []
        confidences = []
        
        for i in range(len(data['text'])):
            if data['conf'][i] != '-1' and data['text'][i].strip():
                x, y, w, h = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
                boxes.append((x, y, w, h))
                text_parts.append(data['text'][i])
                confidences.append(int(data['conf'][i]))
        
        text = ' '.join(text_parts)
        avg_conf = np.mean(confidences) / 100 if confidences else 0
        
        return OCRResult(
            text=text,
            confidence=avg_conf,
            bounding_boxes=boxes,
            metadata={'lang': self.lang, 'num_words': len(text_parts)}
        )


class TextExtractor:
    """High-level interface for text extraction"""
    
    def __init__(self, lang: str = 'eng'):
        self.preprocessor = ImagePreprocessor()
        self.ocr = TesseractOCR(lang=lang)
    
    def extract_from_file(self, image_path: str, 
                         preprocess: bool = True) -> OCRResult:
        """
        Extract text from image file
        
        Parameters:
        -----------
        image_path : str
            Path to image file
        preprocess : bool
            Apply preprocessing
        
        Returns:
        --------
        OCRResult
            Extraction results with confidence
        """
        if preprocess:
            image = self.preprocessor.preprocess(image_path)
        else:
            image = cv2.imread(image_path)
        
        result = self.ocr.extract_with_boxes(image)
        result.metadata['file'] = os.path.basename(image_path)
        
        return result
    
    def extract_from_multiple_files(self, image_paths: List[str]) -> List[OCRResult]:
        """Extract text from multiple image files"""
        results = []
        for path in image_paths:
            try:
                result = self.extract_from_file(path)
                results.append(result)
            except Exception as e:
                print(f"Error processing {path}: {e}")
        
        return results


class OCRValidator:
    """Validates OCR results"""
    
    def __init__(self, min_confidence: float = 0.6):
        self.min_confidence = min_confidence
    
    def validate_result(self, result: OCRResult) -> bool:
        """Check if OCR result meets quality threshold"""
        return result.confidence >= self.min_confidence
    
    def validate_text_format(self, text: str) -> Dict[str, bool]:
        """Validate extracted text contains expected patterns"""
        validations = {
            'has_numbers': bool(re.search(r'\d', text)),
            'has_letters': bool(re.search(r'[a-zA-Z]', text)),
            'has_currency': bool(re.search(r'[₹$€£]', text)),
            'has_date': bool(re.search(r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}', text)),
            'min_length': len(text) > 10
        }
        return validations
    
    def suggest_improvements(self, result: OCRResult) -> List[str]:
        """Suggest improvements based on result quality"""
        suggestions = []
        
        if result.confidence < 0.5:
            suggestions.append("Very low confidence - try better image quality")
        elif result.confidence < 0.7:
            suggestions.append("Low confidence - try preprocessing")
        
        if len(result.text) < 50:
            suggestions.append("Very short text - check if full document was captured")
        
        validations = self.validate_text_format(result.text)
        if not validations['has_numbers']:
            suggestions.append("No numbers detected - unusual for financial documents")
        
        return suggestions


class OCRProcessor:
    """Main OCR processing class"""
    
    def __init__(self, lang: str = 'eng', min_confidence: float = 0.6):
        """
        Initialize OCR processor
        
        Parameters:
        -----------
        lang : str
            Language for OCR (eng, hin, eng+hin)
        min_confidence : float
            Minimum confidence threshold
        """
        self.extractor = TextExtractor(lang=lang)
        self.validator = OCRValidator(min_confidence=min_confidence)
    
    def process_document(self, image_path: str, 
                        validate: bool = True) -> Dict:
        """
        Process document and return results
        
        Parameters:
        -----------
        image_path : str
            Path to image file
        validate : bool
            Perform validation
        
        Returns:
        --------
        dict
            Processing results
        """
        # Extract text
        result = self.extractor.extract_from_file(image_path)
        
        # Validate if requested
        validation_results = None
        suggestions = []
        
        if validate:
            is_valid = self.validator.validate_result(result)
            validation_results = self.validator.validate_text_format(result.text)
            suggestions = self.validator.suggest_improvements(result)
        
        return {
            'text': result.text,
            'confidence': result.confidence,
            'is_valid': is_valid if validate else None,
            'validation_details': validation_results,
            'suggestions': suggestions,
            'metadata': result.metadata
        }
    
    def batch_process(self, image_paths: List[str]) -> List[Dict]:
        """Process multiple documents"""
        results = []
        for path in image_paths:
            try:
                result = self.process_document(path)
                results.append(result)
            except Exception as e:
                results.append({
                    'error': str(e),
                    'file': path
                })
        
        return results


# Usage example
if __name__ == "__main__":
    print("="*60)
    print("OCR PROCESSOR MODULE")
    print("="*60)
    
    print("\nExample Usage:")
    print("""
# Initialize OCR processor
ocr = OCRProcessor(lang='eng', min_confidence=0.6)

# Process single document
result = ocr.process_document('invoice.jpg')
print(f"Extracted text: {result['text']}")
print(f"Confidence: {result['confidence']:.2%}")

# Process multiple documents
results = ocr.batch_process(['inv1.jpg', 'inv2.jpg', 'inv3.jpg'])
for i, res in enumerate(results, 1):
    print(f"Document {i}: {res['confidence']:.2%} confidence")
    """)
    
    print("\nSupported Languages:")
    print("• 'eng' - English")
    print("• 'hin' - Hindi")
    print("• 'eng+hin' - English + Hindi (bilingual)")
    
    print("\nPreprocessing Steps:")
    print("1. Denoising - Remove image noise")
    print("2. Deskewing - Correct rotation")
    print("3. Contrast enhancement - Improve readability")
    print("4. Binarization - Convert to black/white")
    print("5. Border removal - Remove margins")
    
    print("\n✓ Module ready for use")

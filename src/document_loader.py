"""
Multi-Format Document Loader
Supports PDF, Excel, CSV, and Image files
"""

import os
import pandas as pd
from typing import Optional, Dict, List, Union
from pathlib import Path
import mimetypes

# PDF libraries
try:
    import PyPDF2
    import pdfplumber
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    print("⚠ PDF libraries not installed. Run: pip install PyPDF2 pdfplumber")

# Excel library
try:
    import openpyxl
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False
    print("⚠ Excel library not installed. Run: pip install openpyxl")

# Image processing
try:
    from PIL import Image
    IMAGE_AVAILABLE = True
except ImportError:
    IMAGE_AVAILABLE = False
    print("⚠ PIL not installed. Run: pip install Pillow")


class PDFLoader:
    """Load and extract text from PDF files"""
    
    def __init__(self):
        if not PDF_AVAILABLE:
            raise ImportError("PDF libraries not available. Install: pip install PyPDF2 pdfplumber")
    
    def extract_text_pypdf2(self, pdf_path: str) -> str:
        """Extract text using PyPDF2 (for native PDFs)"""
        text = ""
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        return text
    
    def extract_text_pdfplumber(self, pdf_path: str) -> str:
        """Extract text using pdfplumber (better for tables)"""
        text = ""
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() + "\n"
        return text
    
    def extract_tables(self, pdf_path: str) -> List[pd.DataFrame]:
        """Extract tables from PDF"""
        tables = []
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_tables = page.extract_tables()
                for table in page_tables:
                    if table:
                        df = pd.DataFrame(table[1:], columns=table[0])
                        tables.append(df)
        return tables
    
    def load(self, pdf_path: str, extract_tables: bool = False) -> Dict:
        """
        Load PDF file
        
        Parameters:
        -----------
        pdf_path : str
            Path to PDF file
        extract_tables : bool
            Whether to extract tables
        
        Returns:
        --------
        dict
            Extracted data
        """
        # Try pdfplumber first (better results)
        try:
            text = self.extract_text_pdfplumber(pdf_path)
        except:
            text = self.extract_text_pypdf2(pdf_path)
        
        result = {
            'text': text,
            'file': os.path.basename(pdf_path),
            'format': 'pdf'
        }
        
        if extract_tables:
            result['tables'] = self.extract_tables(pdf_path)
        
        return result


class ExcelLoader:
    """Load data from Excel files"""
    
    def __init__(self):
        if not EXCEL_AVAILABLE:
            raise ImportError("Excel library not available. Install: pip install openpyxl")
    
    def load_single_sheet(self, excel_path: str, sheet_name: Optional[str] = None) -> pd.DataFrame:
        """Load single sheet from Excel"""
        return pd.read_excel(excel_path, sheet_name=sheet_name)
    
    def load_all_sheets(self, excel_path: str) -> Dict[str, pd.DataFrame]:
        """Load all sheets from Excel"""
        xls = pd.ExcelFile(excel_path)
        sheets = {}
        for sheet_name in xls.sheet_names:
            sheets[sheet_name] = pd.read_excel(xls, sheet_name=sheet_name)
        return sheets
    
    def load(self, excel_path: str, sheet: Optional[str] = None, 
            all_sheets: bool = False) -> Union[pd.DataFrame, Dict]:
        """
        Load Excel file
        
        Parameters:
        -----------
        excel_path : str
            Path to Excel file
        sheet : str, optional
            Specific sheet name
        all_sheets : bool
            Load all sheets
        
        Returns:
        --------
        DataFrame or dict of DataFrames
        """
        if all_sheets:
            return self.load_all_sheets(excel_path)
        else:
            return self.load_single_sheet(excel_path, sheet)


class CSVLoader:
    """Load data from CSV files"""
    
    def __init__(self):
        pass
    
    def detect_encoding(self, csv_path: str) -> str:
        """Detect file encoding"""
        encodings = ['utf-8', 'latin1', 'iso-8859-1', 'cp1252']
        
        for encoding in encodings:
            try:
                with open(csv_path, 'r', encoding=encoding) as f:
                    f.read()
                return encoding
            except UnicodeDecodeError:
                continue
        
        return 'utf-8'  # Default
    
    def detect_delimiter(self, csv_path: str, encoding: str = 'utf-8') -> str:
        """Detect CSV delimiter"""
        with open(csv_path, 'r', encoding=encoding) as f:
            first_line = f.readline()
        
        delimiters = [',', ';', '\t', '|']
        delimiter_counts = {d: first_line.count(d) for d in delimiters}
        
        return max(delimiter_counts, key=delimiter_counts.get)
    
    def load(self, csv_path: str, **kwargs) -> pd.DataFrame:
        """
        Load CSV file with auto-detection
        
        Parameters:
        -----------
        csv_path : str
            Path to CSV file
        **kwargs : dict
            Additional pandas read_csv parameters
        """
        # Auto-detect encoding if not provided
        if 'encoding' not in kwargs:
            kwargs['encoding'] = self.detect_encoding(csv_path)
        
        # Auto-detect delimiter if not provided
        if 'delimiter' not in kwargs and 'sep' not in kwargs:
            kwargs['sep'] = self.detect_delimiter(csv_path, kwargs['encoding'])
        
        return pd.read_csv(csv_path, **kwargs)


class ImageLoader:
    """Load and verify image files"""
    
    def __init__(self):
        if not IMAGE_AVAILABLE:
            raise ImportError("PIL not available. Install: pip install Pillow")
    
    def load(self, image_path: str) -> Dict:
        """
        Load image file
        
        Parameters:
        -----------
        image_path : str
            Path to image file
        
        Returns:
        --------
        dict
            Image metadata
        """
        img = Image.open(image_path)
        
        return {
            'path': image_path,
            'format': img.format,
            'mode': img.mode,
            'size': img.size,
            'width': img.width,
            'height': img.height,
            'file': os.path.basename(image_path)
        }
    
    def validate_for_ocr(self, image_path: str) -> Dict[str, bool]:
        """Check if image is suitable for OCR"""
        img = Image.open(image_path)
        
        validations = {
            'min_width': img.width >= 400,
            'min_height': img.height >= 300,
            'aspect_ratio_ok': 0.5 <= (img.width / img.height) <= 2.0,
            'format_supported': img.format in ['PNG', 'JPEG', 'JPG', 'TIFF']
        }
        
        validations['is_suitable'] = all(validations.values())
        
        return validations


class DocumentLoader:
    """Universal document loader with format auto-detection"""
    
    def __init__(self):
        self.pdf_loader = PDFLoader() if PDF_AVAILABLE else None
        self.excel_loader = ExcelLoader() if EXCEL_AVAILABLE else None
        self.csv_loader = CSVLoader()
        self.image_loader = ImageLoader() if IMAGE_AVAILABLE else None
        
        # Supported extensions
        self.format_map = {
            '.pdf': 'pdf',
            '.csv': 'csv',
            '.xlsx': 'excel',
            '.xls': 'excel',
            '.xlsm': 'excel',
            '.jpg': 'image',
            '.jpeg': 'image',
            '.png': 'image',
            '.tiff': 'image',
            '.bmp': 'image'
        }
    
    def detect_format(self, file_path: str) -> str:
        """Detect file format from extension"""
        ext = Path(file_path).suffix.lower()
        return self.format_map.get(ext, 'unknown')
    
    def load_document(self, file_path: str, **kwargs) -> Union[Dict, pd.DataFrame]:
        """
        Load any supported document format
        
        Parameters:
        -----------
        file_path : str
            Path to file
        **kwargs : dict
            Format-specific parameters
        
        Returns:
        --------
        Data in appropriate format
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        format_type = self.detect_format(file_path)
        
        print(f"Loading {format_type} file: {os.path.basename(file_path)}")
        
        if format_type == 'pdf':
            if not self.pdf_loader:
                raise ImportError("PDF support not available")
            return self.pdf_loader.load(file_path, **kwargs)
        
        elif format_type == 'excel':
            if not self.excel_loader:
                raise ImportError("Excel support not available")
            return self.excel_loader.load(file_path, **kwargs)
        
        elif format_type == 'csv':
            return self.csv_loader.load(file_path, **kwargs)
        
        elif format_type == 'image':
            if not self.image_loader:
                raise ImportError("Image support not available")
            return self.image_loader.load(file_path)
        
        else:
            raise ValueError(f"Unsupported format: {format_type}")
    
    def batch_load(self, file_paths: List[str], **kwargs) -> List[Union[Dict, pd.DataFrame]]:
        """Load multiple documents"""
        results = []
        for path in file_paths:
            try:
                data = self.load_document(path, **kwargs)
                results.append({
                    'file': os.path.basename(path),
                    'format': self.detect_format(path),
                    'data': data,
                    'status': 'success'
                })
            except Exception as e:
                results.append({
                    'file': os.path.basename(path),
                    'format': self.detect_format(path),
                    'error': str(e),
                    'status': 'failed'
                })
        
        return results
    
    def list_supported_formats(self) -> Dict[str, List[str]]:
        """List all supported file formats"""
        formats = {
            'pdf': ['.pdf'] if self.pdf_loader else [],
            'excel': ['.xlsx', '.xls', '.xlsm'] if self.excel_loader else [],
            'csv': ['.csv'],
            'image': ['.jpg', '.jpeg', '.png', '.tiff', '.bmp'] if self.image_loader else []
        }
        
        return {k: v for k, v in formats.items() if v}


# Usage example
if __name__ == "__main__":
    print("="*60)
    print("MULTI-FORMAT DOCUMENT LOADER")
    print("="*60)
    
    # Initialize loader
    loader = DocumentLoader()
    
    # List supported formats
    print("\nSupported Formats:")
    supported = loader.list_supported_formats()
    for format_type, extensions in supported.items():
        print(f"  {format_type}: {', '.join(extensions)}")
    
    print("\nExample Usage:")
    print("""
# Load CSV file
df = loader.load_document('data.csv')

# Load Excel file (specific sheet)
df = loader.load_document('data.xlsx', sheet='Sheet1')

# Load Excel file (all sheets)
sheets = loader.load_document('data.xlsx', all_sheets=True)

# Load PDF file
pdf_data = loader.load_document('invoice.pdf')
print(pdf_data['text'])

# Load image file (metadata only, use OCR for text)
img_data = loader.load_document('receipt.jpg')
print(f"Image size: {img_data['size']}")

# Batch load multiple files
files = ['file1.pdf', 'file2.csv', 'file3.xlsx']
results = loader.batch_load(files)
    """)
    
    print("\n✓ Module ready for use")

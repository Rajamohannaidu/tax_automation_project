#!/usr/bin/env python3
"""
Setup Verification Script
Checks if all required packages are installed correctly
"""

import sys
import importlib.util

# Define required packages with their import names
REQUIRED_PACKAGES = {
    'pandas': 'pandas',
    'numpy': 'numpy',
    'scikit-learn': 'sklearn',
    'xgboost': 'xgboost',
    'matplotlib': 'matplotlib',
    'seaborn': 'seaborn',
    'streamlit': 'streamlit',
    'plotly': 'plotly',
    'reportlab': 'reportlab',
    'openpyxl': 'openpyxl',
    'joblib': 'joblib',
    'imbalanced-learn': 'imblearn'
}

OPTIONAL_PACKAGES = {
    'lightgbm': 'lightgbm',
    'tensorflow': 'tensorflow',
    'nltk': 'nltk',
    'spacy': 'spacy'
}

# ANSI color codes
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def check_python_version():
    """Check if Python version is adequate"""
    version = sys.version_info
    print(f"\n{BLUE}Python Version Check:{RESET}")
    print(f"  Current: Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 8:
        print(f"  {GREEN}✓ Python version is adequate (3.8+){RESET}")
        return True
    else:
        print(f"  {RED}✗ Python 3.8+ required{RESET}")
        return False

def check_package(package_name, import_name):
    """Check if a package is installed and importable"""
    try:
        module = importlib.import_module(import_name)
        version = getattr(module, '__version__', 'unknown')
        print(f"  {GREEN}✓{RESET} {package_name:20s} - {version}")
        return True
    except ImportError:
        print(f"  {RED}✗{RESET} {package_name:20s} - NOT INSTALLED")
        return False
    except Exception as e:
        print(f"  {YELLOW}⚠{RESET} {package_name:20s} - ERROR: {str(e)[:40]}")
        return False

def check_file_structure():
    """Check if required files exist"""
    import os
    
    print(f"\n{BLUE}File Structure Check:{RESET}")
    
    required_files = [
        'main.py',
        'app.py',
        'requirements.txt',
        'README.md',
        'src/data_preprocessing.py',
        'src/document_classification.py',
        'src/compliance_validation.py',
        'src/tax_filing_automation.py',
        'data/tax_data.csv'
    ]
    
    all_present = True
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"  {GREEN}✓{RESET} {file_path}")
        else:
            print(f"  {RED}✗{RESET} {file_path} - MISSING")
            all_present = False
    
    return all_present

def main():
    """Main verification function"""
    print("="*60)
    print("TAX AUTOMATION SYSTEM - SETUP VERIFICATION")
    print("="*60)
    
    # Check Python version
    python_ok = check_python_version()
    
    # Check required packages
    print(f"\n{BLUE}Required Packages:{RESET}")
    required_ok = all(
        check_package(name, import_name) 
        for name, import_name in REQUIRED_PACKAGES.items()
    )
    
    # Check optional packages
    print(f"\n{BLUE}Optional Packages:{RESET}")
    for name, import_name in OPTIONAL_PACKAGES.items():
        check_package(name, import_name)
    
    # Check file structure
    files_ok = check_file_structure()
    
    # Final summary
    print("\n" + "="*60)
    print("VERIFICATION SUMMARY")
    print("="*60)
    
    if python_ok and required_ok and files_ok:
        print(f"\n{GREEN}✓ ALL CHECKS PASSED!{RESET}")
        print("\nYou can now run the project:")
        print(f"  {BLUE}python main.py{RESET}           - Run complete pipeline")
        print(f"  {BLUE}streamlit run app.py{RESET}    - Launch web interface")
        return 0
    else:
        print(f"\n{RED}✗ SOME CHECKS FAILED{RESET}")
        
        if not python_ok:
            print(f"\n{YELLOW}→ Install Python 3.8+ from python.org{RESET}")
        
        if not required_ok:
            print(f"\n{YELLOW}→ Install missing packages:{RESET}")
            print(f"  {BLUE}pip install -r requirements.txt{RESET}")
        
        if not files_ok:
            print(f"\n{YELLOW}→ Ensure you're in the correct directory{RESET}")
            print(f"  {BLUE}cd tax_automation_project{RESET}")
        
        return 1

if __name__ == "__main__":
    try:
        exit_code = main()
        print()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\nVerification cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n{RED}ERROR: {str(e)}{RESET}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

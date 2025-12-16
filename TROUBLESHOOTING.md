# 🔧 Installation Troubleshooting Guide

## Common Issues and Solutions

This guide covers the most common installation problems and their solutions.

---

## 📌 Table of Contents

1. [Python Issues](#python-issues)
2. [Virtual Environment Issues](#virtual-environment-issues)
3. [Package Installation Issues](#package-installation-issues)
4. [Platform-Specific Issues](#platform-specific-issues)
5. [Runtime Issues](#runtime-issues)
6. [Quick Fixes](#quick-fixes)

---

## 🐍 Python Issues

### Issue 1: Python not found

**Symptoms:**
```
'python' is not recognized as an internal or external command
```

**Solutions:**

**Windows:**
```powershell
# Download Python from python.org
# During installation, check "Add Python to PATH"

# OR manually add to PATH:
# 1. Search for "Environment Variables"
# 2. Edit PATH
# 3. Add: C:\Python39 (or your Python installation path)

# Verify:
python --version
```

**macOS:**
```bash
# Install using Homebrew
brew install python3

# OR download from python.org

# Verify:
python3 --version
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install python3 python3-pip python3-venv

# Verify:
python3 --version
```

---

### Issue 2: Wrong Python version

**Symptoms:**
```
Your Python version is 2.7, but 3.8+ is required
```

**Solution:**
```bash
# Use python3 instead of python
python3 -m venv venv
source venv/bin/activate
python3 main.py
```

---

## 🔒 Virtual Environment Issues

### Issue 3: venv module not found

**Symptoms:**
```
No module named venv
```

**Solutions:**

**Ubuntu/Debian:**
```bash
sudo apt-get install python3-venv
```

**CentOS/RHEL:**
```bash
sudo yum install python3-virtualenv
```

**macOS:**
```bash
# Usually pre-installed with Python 3
# If not, reinstall Python from python.org
```

**Windows:**
```powershell
# Reinstall Python from python.org
# Make sure to select "pip" and "venv" during installation
```

---

### Issue 4: Cannot activate virtual environment (Windows)

**Symptoms:**
```
Execution of scripts is disabled on this system
```

**Solution:**
```powershell
# Run as Administrator
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then try again:
.\venv\Scripts\Activate.ps1
```

---

### Issue 5: Virtual environment activation not working

**Symptoms:**
- Command prompt doesn't show (venv)
- pip installs packages globally

**Solutions:**

**Check activation:**
```bash
# Windows
where python
# Should show: C:\path\to\project\venv\Scripts\python.exe

# Linux/macOS
which python
# Should show: /path/to/project/venv/bin/python
```

**Force reactivation:**
```bash
# Deactivate first
deactivate

# Then reactivate
source venv/bin/activate  # Linux/macOS
.\venv\Scripts\Activate.ps1  # Windows
```

---

## 📦 Package Installation Issues

### Issue 6: pip install fails with SSL error

**Symptoms:**
```
SSL: CERTIFICATE_VERIFY_FAILED
```

**Solutions:**

**Option 1: Use trusted host**
```bash
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

**Option 2: Update certificates**
```bash
# macOS
pip install --upgrade certifi

# Windows/Linux
pip install --upgrade pip certifi
```

**Option 3: Disable SSL (not recommended)**
```bash
pip install --trusted-host pypi.python.org --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

---

### Issue 7: Specific package fails to install

**Symptoms:**
```
ERROR: Failed building wheel for [package]
```

**Solutions:**

**For XGBoost:**
```bash
# Windows
pip install xgboost --no-build-isolation

# Linux
sudo apt-get install libgomp1
pip install xgboost

# macOS
brew install libomp
pip install xgboost
```

**For TensorFlow (optional):**
```bash
# Skip TensorFlow if not needed
pip install pandas numpy scikit-learn xgboost matplotlib seaborn streamlit

# OR install CPU version only
pip install tensorflow-cpu
```

**For python-docx:**
```bash
pip install --upgrade lxml
pip install python-docx
```

---

### Issue 8: Out of memory during installation

**Symptoms:**
```
MemoryError
Killed
```

**Solutions:**

**Option 1: Install without cache**
```bash
pip install --no-cache-dir -r requirements.txt
```

**Option 2: Install one by one**
```bash
pip install pandas
pip install numpy
pip install scikit-learn
pip install xgboost
pip install matplotlib
pip install seaborn
pip install streamlit
pip install reportlab
pip install openpyxl
```

**Option 3: Increase swap space (Linux)**
```bash
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

---

### Issue 9: Package version conflicts

**Symptoms:**
```
ERROR: pip's dependency resolver does not currently take into account all the packages that are installed
```

**Solutions:**

**Option 1: Use specific versions**
```bash
pip install pandas==2.0.3
pip install numpy==1.24.3
pip install scikit-learn==1.3.0
```

**Option 2: Fresh install**
```bash
deactivate
rm -rf venv
python -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

**Option 3: Install core packages only**
```bash
pip install pandas numpy scikit-learn matplotlib seaborn joblib
```

---

## 💻 Platform-Specific Issues

### Issue 10: Long path error (Windows)

**Symptoms:**
```
FileNotFoundError: [Errno 2] No such file or directory
```

**Solution:**
```powershell
# Enable long paths (Run as Administrator)
reg add HKLM\SYSTEM\CurrentControlSet\Control\FileSystem /v LongPathsEnabled /t REG_DWORD /d 1 /f

# OR use shorter path
cd C:\
mkdir ml
cd ml
# Extract project here
```

---

### Issue 11: Permission denied (Linux/macOS)

**Symptoms:**
```
PermissionError: [Errno 13] Permission denied
```

**Solutions:**

**Option 1: Use user install**
```bash
pip install --user -r requirements.txt
```

**Option 2: Fix permissions**
```bash
sudo chown -R $USER:$USER ~/path/to/project
```

**Option 3: Don't use sudo with pip in venv**
```bash
# Wrong:
sudo pip install -r requirements.txt

# Correct:
pip install -r requirements.txt
```

---

### Issue 12: Homebrew issues (macOS)

**Symptoms:**
```
Warning: Python formulae not linking to Homebrew
```

**Solution:**
```bash
# Reinstall Python
brew uninstall python
brew install python3

# Link Python
brew link --overwrite python@3.9

# Update PATH
echo 'export PATH="/usr/local/opt/python/libexec/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

---

## 🚀 Runtime Issues

### Issue 13: Module not found when running

**Symptoms:**
```
ModuleNotFoundError: No module named 'pandas'
```

**Solutions:**

**Verify venv is activated:**
```bash
# You should see (venv) in prompt
# If not, activate:
source venv/bin/activate  # Linux/macOS
.\venv\Scripts\Activate.ps1  # Windows
```

**Check Python location:**
```bash
which python  # Should show venv path
```

**Reinstall in venv:**
```bash
deactivate
source venv/bin/activate
pip install -r requirements.txt
```

---

### Issue 14: Streamlit not launching

**Symptoms:**
```
streamlit: command not found
```

**Solutions:**

**Option 1: Use python -m**
```bash
python -m streamlit run app.py
```

**Option 2: Reinstall streamlit**
```bash
pip uninstall streamlit
pip install streamlit
```

**Option 3: Check PATH**
```bash
# Add to PATH
export PATH="$PATH:$HOME/.local/bin"  # Linux/macOS
```

---

### Issue 15: Import errors despite installation

**Symptoms:**
```
ImportError: cannot import name 'something'
```

**Solutions:**

**Clear Python cache:**
```bash
find . -type d -name __pycache__ -exec rm -r {} +
find . -type f -name "*.pyc" -delete
```

**Reinstall problematic package:**
```bash
pip uninstall [package]
pip install --no-cache-dir [package]
```

---

## ⚡ Quick Fixes

### Nuclear Option: Complete Reset

If nothing else works:

```bash
# 1. Completely remove virtual environment
deactivate
rm -rf venv

# 2. Remove Python cache
find . -type d -name __pycache__ -exec rm -r {} +
find . -type f -name "*.pyc" -delete

# 3. Create fresh venv
python3 -m venv venv
source venv/bin/activate

# 4. Upgrade pip
python -m pip install --upgrade pip

# 5. Install essential packages only
pip install pandas numpy scikit-learn matplotlib seaborn streamlit joblib

# 6. Test
python -c "import pandas, numpy, sklearn; print('Success!')"

# 7. If successful, install remaining packages
pip install xgboost lightgbm reportlab openpyxl imbalanced-learn
```

---

### Minimal Installation

If you just want to run the core features:

```bash
# Install only essential packages
pip install pandas numpy scikit-learn matplotlib seaborn joblib

# Skip optional packages
# - xgboost (use Random Forest instead)
# - streamlit (use command line only)
# - tensorflow (not needed)
# - nltk/spacy (not needed for basic version)
```

Then run:
```bash
python src/data_preprocessing.py
python src/document_classification.py
```

---

## 🆘 Getting More Help

### Check Package Versions

```bash
pip list
python -c "import sklearn; print(sklearn.__version__)"
```

### Enable Verbose Output

```bash
pip install -v -r requirements.txt
python -v main.py
```

### Check System Info

```bash
# Python version
python --version

# Pip version
pip --version

# OS info
# Linux
uname -a
# macOS
sw_vers
# Windows
systeminfo | findstr /C:"OS"

# Disk space
df -h  # Linux/macOS
wmic logicaldisk get size,freespace,caption  # Windows
```

### Create Issue Report

If you need to report an issue, include:

```bash
# Run this and save output
echo "=== System Info ===" > debug_info.txt
python --version >> debug_info.txt
pip --version >> debug_info.txt
echo "=== Installed Packages ===" >> debug_info.txt
pip list >> debug_info.txt
echo "=== Python Path ===" >> debug_info.txt
which python >> debug_info.txt  # or 'where python' on Windows
```

---

## 📚 Additional Resources

- **Python Documentation**: https://docs.python.org/3/
- **Pip Documentation**: https://pip.pypa.io/
- **Virtual Environments**: https://docs.python.org/3/tutorial/venv.html
- **Stack Overflow**: https://stackoverflow.com/questions/tagged/python
- **Python Discord**: https://discord.gg/python

---

## ✅ Verification Script

Save this as `verify_setup.py` and run to check everything:

```python
#!/usr/bin/env python3
"""Verify all packages are installed correctly"""

import sys

packages = [
    'pandas', 'numpy', 'sklearn', 'xgboost', 
    'matplotlib', 'seaborn', 'streamlit', 
    'reportlab', 'openpyxl', 'joblib'
]

print("Checking package installation...\n")

success = True
for package in packages:
    try:
        __import__(package)
        print(f"✓ {package:20s} - OK")
    except ImportError as e:
        print(f"✗ {package:20s} - MISSING")
        success = False

print("\n" + "="*50)
if success:
    print("✓ All packages installed successfully!")
    print("You can now run: python main.py")
else:
    print("✗ Some packages are missing.")
    print("Run: pip install -r requirements.txt")
    sys.exit(1)
```

Run with:
```bash
python verify_setup.py
```

---

**Last Updated:** December 2025  
**For:** Tax Automation Project  
**Tested On:** Windows 10/11, Ubuntu 20.04+, macOS 12+

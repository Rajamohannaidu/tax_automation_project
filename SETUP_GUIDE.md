# 🔧 Complete Setup Guide - Virtual Environment & Installation

## Step-by-Step Setup Instructions

### 📋 Prerequisites

Before starting, ensure you have:
- Python 3.8 or higher installed
- pip (Python package installer)
- Administrative/sudo access (for some installations)

**Check Python version:**
```bash
python --version
# OR
python3 --version
```

If Python is not installed, download from: https://www.python.org/downloads/

---

## 🚀 Setup Process

### **Step 1: Extract the Project**

```bash
# If you have the .tar.gz file
tar -xzf tax_automation_project.tar.gz

# OR if you have a .zip file
unzip tax_automation_project.zip

# Navigate to the project directory
cd tax_automation_project
```

**Verify the structure:**
```bash
ls -la
# You should see: README.md, main.py, app.py, requirements.txt, src/, data/, etc.
```

---

### **Step 2: Create Virtual Environment**

#### **On Windows:**

```bash
# Create virtual environment
python -m venv venv

# Activate the virtual environment
venv\Scripts\activate

# You should see (venv) in your command prompt
```

#### **On macOS/Linux:**

```bash
# Create virtual environment
python3 -m venv venv

# Activate the virtual environment
source venv/bin/activate

# You should see (venv) in your terminal prompt
```

**Verify activation:**
```bash
which python  # On macOS/Linux
where python  # On Windows

# Should show path inside your venv folder
```

---

### **Step 3: Upgrade pip**

```bash
# Upgrade pip to latest version
python -m pip install --upgrade pip

# Verify pip version
pip --version
```

---

### **Step 4: Install Requirements**

#### **Option A: Install All at Once (Recommended)**

```bash
pip install -r requirements.txt
```

This will install all dependencies. It may take 5-10 minutes.

#### **Option B: Install Core Packages First**

If you encounter errors, try installing in stages:

```bash
# Stage 1: Core data science libraries
pip install pandas numpy matplotlib seaborn

# Stage 2: Machine learning libraries
pip install scikit-learn xgboost lightgbm imbalanced-learn

# Stage 3: Visualization
pip install plotly

# Stage 4: Web framework
pip install streamlit gradio

# Stage 5: Document processing
pip install reportlab openpyxl python-dateutil joblib tqdm

# Stage 6: Optional (NLP - if needed later)
pip install nltk spacy transformers
```

---

### **Step 5: Verify Installation**

```bash
# Test if all packages are installed
python -c "import pandas, numpy, sklearn, xgboost, streamlit, matplotlib; print('✅ All packages installed successfully!')"
```

**Expected output:**
```
✅ All packages installed successfully!
```

---

### **Step 6: Run the Project**

#### **Option A: Run Complete Pipeline**

```bash
python main.py
```

**What happens:**
- Processes all data
- Trains ML models
- Generates reports
- Creates visualizations
- Saves outputs to `outputs/` folder

**Expected runtime:** 5-10 minutes

#### **Option B: Launch Web Interface**

```bash
streamlit run app.py
```

**What happens:**
- Starts local web server
- Opens browser automatically
- Interactive dashboard at `http://localhost:8501`

---

## 🔍 Troubleshooting

### **Issue 1: Python not found**

**Error:** `python: command not found`

**Solution:**
```bash
# Try python3 instead
python3 -m venv venv

# Or install Python from python.org
```

---

### **Issue 2: venv module not found**

**Error:** `No module named venv`

**Solution on Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install python3-venv
```

**Solution on Windows:**
```bash
# Reinstall Python with pip and venv included
# Download from python.org
```

---

### **Issue 3: Permission denied**

**Error:** `Permission denied` during installation

**Solution on macOS/Linux:**
```bash
# Use --user flag
pip install --user -r requirements.txt

# OR use sudo (not recommended for venv)
sudo pip install -r requirements.txt
```

**Solution on Windows:**
```bash
# Run Command Prompt as Administrator
# Right-click > Run as Administrator
```

---

### **Issue 4: Package installation fails**

**Error:** Specific package fails to install

**Solution:**
```bash
# Install failed package separately with verbose output
pip install <package-name> -v

# Example:
pip install xgboost -v

# Try upgrading pip and setuptools
pip install --upgrade pip setuptools wheel
```

---

### **Issue 5: Long package names error (Windows)**

**Error:** File path too long on Windows

**Solution:**
```bash
# Enable long paths in Windows
# Run as Administrator:
reg add HKLM\SYSTEM\CurrentControlSet\Control\FileSystem /v LongPathsEnabled /t REG_DWORD /d 1 /f

# OR create venv in shorter path
cd C:\
mkdir projects
cd projects
# Extract project here
```

---

### **Issue 6: SSL Certificate error**

**Error:** `SSL: CERTIFICATE_VERIFY_FAILED`

**Solution:**
```bash
# Install with trusted host
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

---

### **Issue 7: Streamlit not launching**

**Error:** Streamlit command not found

**Solution:**
```bash
# Verify streamlit is installed
pip show streamlit

# If not installed
pip install streamlit

# Try running with python -m
python -m streamlit run app.py
```

---

### **Issue 8: Out of memory during installation**

**Error:** Memory error during pip install

**Solution:**
```bash
# Install packages one by one
pip install pandas
pip install numpy
pip install scikit-learn
# ... etc

# OR increase pip cache
pip install --no-cache-dir -r requirements.txt
```

---

## 🎯 Quick Verification Checklist

After installation, verify everything works:

```bash
# 1. Check Python version
python --version

# 2. Check virtual environment is active
which python  # Should show venv path

# 3. Check pandas import
python -c "import pandas; print(pandas.__version__)"

# 4. Check scikit-learn import
python -c "import sklearn; print(sklearn.__version__)"

# 5. Check xgboost import
python -c "import xgboost; print(xgboost.__version__)"

# 6. Check streamlit import
python -c "import streamlit; print(streamlit.__version__)"

# 7. List all installed packages
pip list
```

**All commands should execute without errors!**

---

## 📦 Alternative: Using Conda (Optional)

If you prefer Conda over venv:

```bash
# Create conda environment
conda create -n tax_automation python=3.9

# Activate environment
conda activate tax_automation

# Install packages
pip install -r requirements.txt

# OR use conda install
conda install pandas numpy scikit-learn matplotlib seaborn
pip install xgboost streamlit reportlab openpyxl
```

---

## 🎓 Complete Installation Script

### **For Windows (PowerShell):**

```powershell
# Save this as setup.ps1
cd tax_automation_project
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -c "import pandas, sklearn, xgboost, streamlit; print('Setup complete!')"
```

Run with: `powershell -ExecutionPolicy Bypass -File setup.ps1`

### **For macOS/Linux (Bash):**

```bash
#!/bin/bash
# Save this as setup.sh

cd tax_automation_project
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -c "import pandas, sklearn, xgboost, streamlit; print('Setup complete!')"
```

Run with: `bash setup.sh`

---

## 🌟 Best Practices

1. **Always activate venv** before running the project:
   ```bash
   source venv/bin/activate  # macOS/Linux
   venv\Scripts\activate     # Windows
   ```

2. **Deactivate when done**:
   ```bash
   deactivate
   ```

3. **Update packages periodically**:
   ```bash
   pip install --upgrade -r requirements.txt
   ```

4. **Freeze your environment**:
   ```bash
   pip freeze > requirements_frozen.txt
   ```

5. **Clean install if needed**:
   ```bash
   deactivate
   rm -rf venv
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

---

## 📊 Package Size Information

**Total download size:** ~500-800 MB  
**Installation space:** ~2-3 GB  
**Time required:** 5-15 minutes (depending on internet speed)

**Largest packages:**
- TensorFlow (optional): ~500 MB
- PyTorch (optional): ~800 MB
- XGBoost: ~20 MB
- Scikit-learn: ~30 MB
- Pandas: ~50 MB

---

## 🆘 Still Having Issues?

### **Option 1: Minimal Installation**

Install only essential packages:

```bash
pip install pandas numpy scikit-learn matplotlib seaborn joblib
```

Then run basic features:
```bash
python src/data_preprocessing.py
```

### **Option 2: Use Google Colab**

Upload project to Google Colab (no local installation needed):

```python
# In Colab notebook
!pip install -r requirements.txt
!python main.py
```

### **Option 3: Use Docker (Advanced)**

```dockerfile
# Dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py"]
```

---

## ✅ Success Indicators

You'll know setup is successful when:

1. ✅ Virtual environment activates without errors
2. ✅ All packages install successfully
3. ✅ `python main.py` runs without import errors
4. ✅ `streamlit run app.py` launches the dashboard
5. ✅ Outputs are generated in `outputs/` folder

---

## 📞 Getting Help

If you're still stuck:

1. Check the error message carefully
2. Google the specific error
3. Check package documentation
4. Try Stack Overflow
5. Ask in Python communities

---

## 🎉 You're Ready!

Once installation is complete, proceed with:

```bash
# Run the complete pipeline
python main.py

# OR launch the web interface
streamlit run app.py
```

**Happy coding!** 🚀

---

**Last Updated:** December 2025  
**Python Version:** 3.8+  
**Platform:** Windows, macOS, Linux

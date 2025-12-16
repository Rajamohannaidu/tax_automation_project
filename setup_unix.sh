#!/bin/bash

# Tax Automation Project - Linux/macOS Setup Script
# Bash script to automate virtual environment setup and package installation

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${CYAN}========================================"
echo -e "Tax Automation System - Setup Script"
echo -e "========================================${NC}"
echo ""

# Check Python installation
echo -e "${YELLOW}Step 1: Checking Python installation...${NC}"

if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
    PYTHON_VERSION=$(python3 --version)
    echo -e "${GREEN}✓ Python found: $PYTHON_VERSION${NC}"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
    PYTHON_VERSION=$(python --version)
    echo -e "${GREEN}✓ Python found: $PYTHON_VERSION${NC}"
else
    echo -e "${RED}✗ Python not found! Please install Python 3.8+${NC}"
    exit 1
fi

# Check if we're in the correct directory
if [ ! -f "requirements.txt" ]; then
    echo -e "${RED}✗ requirements.txt not found!${NC}"
    echo -e "${YELLOW}Please run this script from the tax_automation_project directory${NC}"
    exit 1
fi

echo ""
echo -e "${YELLOW}Step 2: Creating virtual environment...${NC}"

# Remove old venv if exists
if [ -d "venv" ]; then
    echo -e "${YELLOW}Removing old virtual environment...${NC}"
    rm -rf venv
fi

# Create new virtual environment
$PYTHON_CMD -m venv venv

if [ $? -ne 0 ]; then
    echo -e "${RED}✗ Failed to create virtual environment!${NC}"
    echo -e "${YELLOW}Try installing: sudo apt-get install python3-venv (Ubuntu/Debian)${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Virtual environment created${NC}"

echo ""
echo -e "${YELLOW}Step 3: Activating virtual environment...${NC}"

# Activate virtual environment
source venv/bin/activate

if [ $? -ne 0 ]; then
    echo -e "${RED}✗ Failed to activate virtual environment!${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Virtual environment activated${NC}"

echo ""
echo -e "${YELLOW}Step 4: Upgrading pip...${NC}"

python -m pip install --upgrade pip --quiet

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ pip upgraded successfully${NC}"
else
    echo -e "${YELLOW}⚠ Warning: pip upgrade failed, continuing anyway...${NC}"
fi

echo ""
echo -e "${YELLOW}Step 5: Installing required packages...${NC}"
echo -e "${YELLOW}This may take 5-10 minutes. Please wait...${NC}"
echo ""

# Install requirements with progress
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo -e "${RED}✗ Package installation failed!${NC}"
    echo -e "${YELLOW}Try installing packages manually with: pip install <package-name>${NC}"
    exit 1
fi

echo ""
echo -e "${YELLOW}Step 6: Verifying installation...${NC}"

# Test imports
python << EOF
try:
    import pandas
    import numpy
    import sklearn
    import xgboost
    import matplotlib
    import seaborn
    import streamlit
    print('${GREEN}✓ All core packages imported successfully!${NC}')
    exit(0)
except ImportError as e:
    print('${RED}✗ Import error:', str(e), '${NC}')
    exit(1)
EOF

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Package verification successful${NC}"
else
    echo -e "${YELLOW}⚠ Warning: Some packages may not be installed correctly${NC}"
fi

echo ""
echo -e "${CYAN}========================================"
echo -e "${GREEN}Setup Complete!${NC}"
echo -e "${CYAN}========================================${NC}"
echo ""
echo -e "${NC}To run the project:${NC}"
echo -e "  1. Make sure virtual environment is activated (you should see '(venv)' in prompt)"
echo -e "  2. Run: ${CYAN}python main.py${NC}"
echo -e "  OR"
echo -e "  3. Run: ${CYAN}streamlit run app.py${NC}"
echo ""
echo -e "${NC}To activate venv in future sessions:${NC}"
echo -e "  ${CYAN}source venv/bin/activate${NC}"
echo ""
echo -e "${NC}To deactivate venv:${NC}"
echo -e "  ${CYAN}deactivate${NC}"
echo ""

# List installed packages
echo -e "${YELLOW}Installed packages (first 20):${NC}"
pip list --format=columns | head -20

echo ""
echo -e "${GREEN}You can now run the project!${NC}"
echo ""

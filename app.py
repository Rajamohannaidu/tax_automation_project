"""
Streamlit Web Application for Tax Automation System
Interactive UI for tax filing and compliance validation
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import joblib
import os
import sys
import tempfile
from io import BytesIO

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Import our custom modules
try:
    from ocr_processing import OCRProcessor
    from nlp_extraction import NLPExtractor
    from document_loader import DocumentLoader
    OCR_AVAILABLE = True
except ImportError as e:
    OCR_AVAILABLE = False
    print(f"Warning: OCR modules not available: {e}")

# Page configuration
st.set_page_config(
    page_title="Tax Automation System",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f4788;
        text-align: center;
        padding: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #2c5aa0;
        font-weight: bold;
        margin-top: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 5px solid #1f4788;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border: 1px solid #ffeeba;
        color: #856404;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data(file_path='data/processed_tax_data.csv'):
    """Load processed tax data"""
    if os.path.exists(file_path):
        data = pd.read_csv(file_path)
        data['Transaction_Date'] = pd.to_datetime(data['Transaction_Date'])
        return data
    return None


@st.cache_resource
def load_models():
    """Load trained models"""
    models = {}
    if os.path.exists('models/compliance_validator.pkl'):
        models['compliance'] = joblib.load('models/compliance_validator.pkl')
    if os.path.exists('models/document_classifier.pkl'):
        models['document'] = joblib.load('models/document_classifier.pkl')
    if os.path.exists('models/anomaly_detector.pkl'):
        models['anomaly'] = joblib.load('models/anomaly_detector.pkl')
    return models


@st.cache_resource
def initialize_processors():
    """Initialize OCR and NLP processors"""
    if not OCR_AVAILABLE:
        return None, None, None
    
    try:
        ocr = OCRProcessor()
        nlp = NLPExtractor(use_spacy=False)
        loader = DocumentLoader()
        return ocr, nlp, loader
    except Exception as e:
        st.error(f"Error initializing processors: {e}")
        return None, None, None


def process_uploaded_document(uploaded_file, ocr, nlp):
    """Process uploaded document with OCR and NLP"""
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_path = tmp_file.name
        
        # Step 1: OCR Processing
        with st.spinner("🔍 Extracting text from document..."):
            ocr_result = ocr.process_document(tmp_path, preprocess=True, deskew=True)
        
        # Step 2: NLP Extraction
        if ocr_result['status'] == 'success':
            with st.spinner("🧠 Extracting financial entities..."):
                nlp_result = nlp.process_ocr_output(ocr_result)
            
            # Cleanup
            os.unlink(tmp_path)
            
            return ocr_result, nlp_result
        else:
            os.unlink(tmp_path)
            return ocr_result, None
            
    except Exception as e:
        st.error(f"Error processing document: {e}")
        return None, None


def validate_transaction_data(data_dict):
    """Validate extracted transaction data"""
    issues = []
    
    # Rule 1: Check required fields
    required_fields = ['Transaction_Amount', 'GST_Amount', 'TDS_Amount']
    for field in required_fields:
        if field not in data_dict or data_dict[field] is None:
            issues.append(f"Missing required field: {field}")
    
    # Rule 2: Validate GST rate
    if 'GST_Rate_%' in data_dict:
        valid_gst_rates = [0, 5, 12, 18, 28]
        if data_dict['GST_Rate_%'] not in valid_gst_rates:
            issues.append(f"Invalid GST rate: {data_dict['GST_Rate_%']}% (valid: 0, 5, 12, 18, 28)")
    
    # Rule 3: Validate TDS rate
    if 'TDS_Rate_%' in data_dict:
        valid_tds_rates = [0, 1, 2, 5, 10, 20]
        if data_dict['TDS_Rate_%'] not in valid_tds_rates:
            issues.append(f"Invalid TDS rate: {data_dict['TDS_Rate_%']}% (valid: 0, 1, 2, 5, 10, 20)")
    
    # Rule 4: Validate amount ranges
    if 'Transaction_Amount' in data_dict and data_dict['Transaction_Amount']:
        if data_dict['Transaction_Amount'] < 0:
            issues.append("Transaction amount cannot be negative")
        if data_dict['Transaction_Amount'] > 10000000:
            issues.append("Transaction amount exceeds ₹1 Crore (requires review)")
    
    # Rule 5: Net amount calculation
    if all(k in data_dict and data_dict[k] is not None for k in ['Transaction_Amount', 'GST_Amount', 'TDS_Amount']):
        expected_net = data_dict['Transaction_Amount'] + data_dict['GST_Amount'] - data_dict['TDS_Amount']
        if 'Net_Amount' in data_dict and data_dict['Net_Amount'] is not None:
            if abs(data_dict['Net_Amount'] - expected_net) > 1.0:
                issues.append(f"Net amount mismatch: Expected ₹{expected_net:.2f}, Got ₹{data_dict['Net_Amount']:.2f}")
    
    return {
        'is_valid': len(issues) == 0,
        'issues': issues,
        'issue_count': len(issues)
    }


def classify_document_type(entities):
    """Classify document based on extracted entities and keywords"""
    doc_type = entities.get('document_type', 'Unknown')
    confidence = 0.0
    
    # Calculate confidence based on extracted entities
    if entities.get('invoice_numbers'):
        confidence += 0.3
    if entities.get('gstin_numbers'):
        confidence += 0.2
    if entities.get('pan_numbers'):
        confidence += 0.2
    if entities.get('amounts') and len(entities['amounts']) >= 2:
        confidence += 0.3
    
    return {
        'document_type': doc_type,
        'confidence': min(confidence, 1.0)
    }


def main():
    """Main application function"""
    
    # Header
    st.markdown('<div class="main-header">🏦 AI-Driven Tax Automation System</div>', unsafe_allow_html=True)
    st.markdown("### Automated Tax Filing and Data Compliance Platform")
    
    # Sidebar
    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Select Page",
        ["Dashboard", "Data Explorer", "Compliance Checker", "Tax Reports", "Document Upload"]
    )
    
    # Load data
    data = load_data()
    
    if data is None:
        st.error("⚠️ Data not found. Please run the main pipeline first: `python main.py`")
        return
    
    # ========== DASHBOARD PAGE ==========
    if page == "Dashboard":
        st.markdown('<div class="sub-header">📊 Executive Dashboard</div>', unsafe_allow_html=True)
        
        # Key Metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Transactions",
                f"{len(data):,}",
                delta=None
            )
        
        with col2:
            st.metric(
                "Transaction Amount",
                f"₹{data['Transaction_Amount'].sum()/1000000:.2f}M",
                delta=None
            )
        
        with col3:
            compliance_rate = data['Compliance_Binary'].mean() * 100
            st.metric(
                "Compliance Rate",
                f"{compliance_rate:.1f}%",
                delta=f"{compliance_rate - 50:.1f}%" if compliance_rate > 50 else f"{compliance_rate - 50:.1f}%",
                delta_color="normal"
            )
        
        with col4:
            st.metric(
                "Tax Liability",
                f"₹{data['Total_Tax_Amount'].sum()/1000000:.2f}M",
                delta=None
            )
        
        st.markdown("---")
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            # Income distribution
            fig_income = px.pie(
                data,
                names='Income_Type',
                title='Income Type Distribution',
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            st.plotly_chart(fig_income, use_container_width=True)
        
        with col2:
            # Compliance status
            compliance_data = data['Compliance_Flag'].value_counts()
            fig_compliance = go.Figure(data=[
                go.Bar(
                    x=compliance_data.index,
                    y=compliance_data.values,
                    marker_color=['#2ecc71', '#e74c3c']
                )
            ])
            fig_compliance.update_layout(
                title='Compliance Status',
                xaxis_title='Status',
                yaxis_title='Count'
            )
            st.plotly_chart(fig_compliance, use_container_width=True)
        
        # Monthly trend
        st.markdown("#### 📈 Monthly Transaction Trend")
        monthly_data = data.groupby(data['Transaction_Date'].dt.to_period('M')).agg({
            'Transaction_Amount': 'sum',
            'GST_Amount': 'sum',
            'TDS_Amount': 'sum'
        }).reset_index()
        monthly_data['Transaction_Date'] = monthly_data['Transaction_Date'].astype(str)
        
        fig_trend = go.Figure()
        fig_trend.add_trace(go.Scatter(
            x=monthly_data['Transaction_Date'],
            y=monthly_data['Transaction_Amount'],
            name='Transaction Amount',
            line=dict(color='steelblue', width=3)
        ))
        fig_trend.add_trace(go.Scatter(
            x=monthly_data['Transaction_Date'],
            y=monthly_data['GST_Amount'],
            name='GST Amount',
            line=dict(color='orange', width=2)
        ))
        fig_trend.add_trace(go.Scatter(
            x=monthly_data['Transaction_Date'],
            y=monthly_data['TDS_Amount'],
            name='TDS Amount',
            line=dict(color='green', width=2)
        ))
        fig_trend.update_layout(
            xaxis_title='Month',
            yaxis_title='Amount (₹)',
            hovermode='x unified'
        )
        st.plotly_chart(fig_trend, use_container_width=True)
    
    # ========== DATA EXPLORER PAGE ==========
    elif page == "Data Explorer":
        st.markdown('<div class="sub-header">🔍 Data Explorer</div>', unsafe_allow_html=True)
        
        # Filters
        st.markdown("#### Filters")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            income_types = ['All'] + list(data['Income_Type'].unique())
            selected_income = st.selectbox("Income Type", income_types)
        
        with col2:
            expense_cats = ['All'] + list(data['Expense_Category'].unique())
            selected_expense = st.selectbox("Expense Category", expense_cats)
        
        with col3:
            compliance_filter = st.selectbox(
                "Compliance Status",
                ['All', 'Compliant', 'Non-Compliant']
            )
        
        # Filter data
        filtered_data = data.copy()
        
        if selected_income != 'All':
            filtered_data = filtered_data[filtered_data['Income_Type'] == selected_income]
        
        if selected_expense != 'All':
            filtered_data = filtered_data[filtered_data['Expense_Category'] == selected_expense]
        
        if compliance_filter != 'All':
            filtered_data = filtered_data[filtered_data['Compliance_Flag'] == compliance_filter]
        
        # Display statistics
        st.markdown(f"#### Showing {len(filtered_data):,} records")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Amount", f"₹{filtered_data['Transaction_Amount'].sum():,.2f}")
        with col2:
            st.metric("Total GST", f"₹{filtered_data['GST_Amount'].sum():,.2f}")
        with col3:
            st.metric("Total TDS", f"₹{filtered_data['TDS_Amount'].sum():,.2f}")
        
        # Data table
        st.markdown("#### Transaction Details")
        display_cols = [
            'Invoice_Number', 'Transaction_Date', 'Income_Type',
            'Expense_Category', 'Transaction_Amount', 'GST_Amount',
            'TDS_Amount', 'Compliance_Flag'
        ]
        st.dataframe(
            filtered_data[display_cols].head(100),
            use_container_width=True,
            height=400
        )
        
        # Download button
        csv = filtered_data.to_csv(index=False)
        st.download_button(
            label="📥 Download Filtered Data",
            data=csv,
            file_name=f"filtered_tax_data_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    
    # ========== COMPLIANCE CHECKER PAGE ==========
    elif page == "Compliance Checker":
        st.markdown('<div class="sub-header">✅ Compliance Checker</div>', unsafe_allow_html=True)
        
        # Load models
        models = load_models()
        
        if 'compliance' not in models:
            st.warning("⚠️ Compliance model not found. Please train the model first.")
            return
        
        # Compliance summary
        st.markdown("#### Overall Compliance Summary")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            compliant_count = data['Compliance_Binary'].sum()
            st.metric("Compliant Transactions", f"{compliant_count:,}")
        
        with col2:
            non_compliant = len(data) - compliant_count
            st.metric("Non-Compliant Transactions", f"{non_compliant:,}")
        
        with col3:
            if 'Is_Anomaly' in data.columns:
                anomaly_count = data['Is_Anomaly'].sum()
                st.metric("Anomalies Detected", f"{anomaly_count:,}")
        
        # Validation rules
        st.markdown("#### Validation Rules Status")
        
        if 'Net_Amount_Valid' in data.columns:
            rule_cols = [col for col in data.columns if col.endswith('_Valid') or col.endswith('_Consistent')]
            
            rule_results = []
            for col in rule_cols:
                rule_name = col.replace('_', ' ').title()
                pass_rate = data[col].sum() / len(data) * 100
                rule_results.append({
                    'Rule': rule_name,
                    'Pass Rate': f"{pass_rate:.2f}%",
                    'Passed': data[col].sum(),
                    'Failed': len(data) - data[col].sum()
                })
            
            rule_df = pd.DataFrame(rule_results)
            st.dataframe(rule_df, use_container_width=True)
        
        # Non-compliant transactions
        st.markdown("#### Non-Compliant Transactions")
        non_compliant_data = data[data['Compliance_Binary'] == 0][[
            'Invoice_Number', 'Transaction_Date', 'Transaction_Amount',
            'Compliance_Flag', 'Income_Type', 'Expense_Category'
        ]]
        
        st.dataframe(non_compliant_data.head(50), use_container_width=True)
        
        # Anomaly analysis
        if 'Is_Anomaly' in data.columns:
            st.markdown("#### Anomaly Analysis")
            
            anomaly_data = data[data['Is_Anomaly'] == 1]
            
            fig_anomaly = px.scatter(
                anomaly_data,
                x='Transaction_Amount',
                y='Tax_Burden_Ratio',
                color='Income_Type',
                size='Total_Tax_Amount',
                hover_data=['Invoice_Number', 'Compliance_Flag'],
                title='Anomalous Transactions Analysis'
            )
            st.plotly_chart(fig_anomaly, use_container_width=True)
    
    # ========== TAX REPORTS PAGE ==========
    elif page == "Tax Reports":
        st.markdown('<div class="sub-header">📄 Tax Reports</div>', unsafe_allow_html=True)
        
        # Report selection
        report_type = st.selectbox(
            "Select Report Type",
            ["Income Summary", "Expense Summary", "GST Summary", "TDS Summary", "Deduction Summary"]
        )
        
        if report_type == "Income Summary":
            income_summary = data.groupby('Income_Type').agg({
                'Transaction_Amount': ['sum', 'mean', 'count'],
                'GST_Amount': 'sum',
                'TDS_Amount': 'sum'
            }).round(2)
            income_summary.columns = ['Total Amount', 'Avg Amount', 'Count', 'Total GST', 'Total TDS']
            st.dataframe(income_summary, use_container_width=True)
            
            # Chart
            fig = px.bar(
                income_summary.reset_index(),
                x='Income_Type',
                y='Total Amount',
                title='Income Distribution by Type',
                color='Income_Type'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        elif report_type == "Expense Summary":
            expense_summary = data.groupby('Expense_Category').agg({
                'Transaction_Amount': ['sum', 'mean', 'count'],
                'GST_Amount': 'sum',
                'TDS_Amount': 'sum'
            }).round(2)
            expense_summary.columns = ['Total Amount', 'Avg Amount', 'Count', 'Total GST', 'Total TDS']
            st.dataframe(expense_summary, use_container_width=True)
            
            # Chart
            fig = px.bar(
                expense_summary.reset_index(),
                x='Expense_Category',
                y='Total Amount',
                title='Expense Distribution by Category',
                color='Expense_Category'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        elif report_type == "GST Summary":
            gst_summary = data.groupby('GST_Rate_%').agg({
                'Transaction_Amount': 'sum',
                'GST_Amount': 'sum',
                'Record_ID': 'count'
            }).round(2)
            gst_summary.columns = ['Total Transaction', 'Total GST', 'Count']
            st.dataframe(gst_summary, use_container_width=True)
            
            # Pie chart
            fig = px.pie(
                gst_summary.reset_index(),
                values='Total GST',
                names='GST_Rate_%',
                title='GST Collection by Rate'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        elif report_type == "TDS Summary":
            tds_summary = data.groupby('TDS_Rate_%').agg({
                'Transaction_Amount': 'sum',
                'TDS_Amount': 'sum',
                'Record_ID': 'count'
            }).round(2)
            tds_summary.columns = ['Total Transaction', 'Total TDS', 'Count']
            st.dataframe(tds_summary, use_container_width=True)
        
        elif report_type == "Deduction Summary":
            deduction_summary = data.groupby('Deduction_Section').agg({
                'Transaction_Amount': 'sum',
                'TDS_Amount': 'sum',
                'Record_ID': 'count'
            }).round(2)
            deduction_summary.columns = ['Total Amount', 'Total TDS', 'Count']
            st.dataframe(deduction_summary, use_container_width=True)
    
    # ========== DOCUMENT UPLOAD PAGE ==========
    elif page == "Document Upload":
        st.markdown('<div class="sub-header">📤 Document Upload & Processing</div>', unsafe_allow_html=True)
        
        st.info("💡 Upload financial documents for automated OCR extraction, classification, and compliance validation")
        
        # Check if OCR is available
        if not OCR_AVAILABLE:
            st.error("⚠️ OCR modules not available. Please ensure ocr_processing.py and nlp_extraction.py are installed.")
            st.markdown("""
            **To enable OCR processing:**
            ```bash
            pip install pytesseract opencv-python pdf2image pillow pymupdf
            ```
            """)
            return
        
        # Initialize processors
        ocr, nlp, loader = initialize_processors()
        
        if ocr is None or nlp is None:
            st.error("⚠️ Failed to initialize OCR/NLP processors")
            return
        
        # File uploader
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=['csv', 'xlsx', 'pdf', 'jpg', 'jpeg', 'png', 'tiff', 'bmp'],
            help="Upload invoices, receipts, scanned documents, or transaction data"
        )
        
        if uploaded_file is not None:
            st.success(f"✅ File uploaded: {uploaded_file.name}")
            
            file_type = uploaded_file.name.split('.')[-1].lower()
            
            # ========== STRUCTURED DATA (CSV/Excel) ==========
            if file_type in ['csv', 'xlsx', 'xls']:
                if file_type == 'csv':
                    df = pd.read_csv(uploaded_file)
                else:
                    df = pd.read_excel(uploaded_file)
                
                st.markdown("#### 📊 Data Preview")
                st.dataframe(df.head(10), use_container_width=True)
                
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Records", len(df))
                with col2:
                    st.metric("Columns", len(df.columns))
                with col3:
                    st.metric("Missing Values", df.isnull().sum().sum())
                with col4:
                    completeness = (1 - df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100
                    st.metric("Data Completeness", f"{completeness:.1f}%")
                
                st.markdown("#### 📋 Column Information")
                col_info = pd.DataFrame({
                    'Column': df.columns,
                    'Type': df.dtypes.values,
                    'Non-Null': df.count().values,
                    'Null': df.isnull().sum().values
                })
                st.dataframe(col_info, use_container_width=True)
                
                # Download processed data
                csv_data = df.to_csv(index=False)
                st.download_button(
                    label="📥 Download Data",
                    data=csv_data,
                    file_name=f"processed_{uploaded_file.name}",
                    mime="text/csv"
                )
            
            # ========== DOCUMENT/IMAGE PROCESSING (OCR + NLP) ==========
            elif file_type in ['pdf', 'jpg', 'jpeg', 'png', 'tiff', 'tif', 'bmp']:
                
                # Process button
                if st.button("🚀 Process Document", type="primary"):
                    
                    # Create tabs for different stages
                    tab1, tab2, tab3, tab4 = st.tabs([
                        "📄 OCR Extraction", 
                        "🧠 Entity Extraction", 
                        "🏷️ Classification", 
                        "✅ Compliance Check"
                    ])
                    
                    # Process document
                    ocr_result, nlp_result = process_uploaded_document(uploaded_file, ocr, nlp)
                    
                    # ========== TAB 1: OCR EXTRACTION ==========
                    with tab1:
                        st.markdown("### 📄 OCR Text Extraction")
                        
                        if ocr_result and ocr_result['status'] == 'success':
                            # OCR Metrics
                            col1, col2, col3, col4 = st.columns(4)
                            with col1:
                                confidence = ocr_result.get('confidence', 0)
                                st.metric("Confidence", f"{confidence:.1f}%")
                            with col2:
                                st.metric("Word Count", ocr_result.get('word_count', 0))
                            with col3:
                                st.metric("Char Count", ocr_result.get('char_count', 0))
                            with col4:
                                if 'page_count' in ocr_result:
                                    st.metric("Pages", ocr_result['page_count'])
                                else:
                                    st.metric("Status", "✅ Success")
                            
                            # Display method used
                            if 'method' in ocr_result:
                                st.info(f"📌 Method: {ocr_result['method']}")
                            
                            # Confidence indicator
                            if confidence >= 90:
                                st.success("🎯 Excellent OCR Quality")
                            elif confidence >= 75:
                                st.warning("⚠️ Good OCR Quality (minor issues possible)")
                            else:
                                st.error("❌ Low OCR Quality (consider better scan)")
                            
                            # Extracted text
                            st.markdown("#### Extracted Text:")
                            st.text_area(
                                "Full Text",
                                value=ocr_result['text'],
                                height=300,
                                key="ocr_text"
                            )
                            
                            # Download text
                            st.download_button(
                                label="📥 Download Text",
                                data=ocr_result['text'],
                                file_name=f"{uploaded_file.name}_extracted.txt",
                                mime="text/plain"
                            )
                        else:
                            st.error(f"❌ OCR Failed: {ocr_result.get('error', 'Unknown error')}")
                    
                    # ========== TAB 2: ENTITY EXTRACTION ==========
                    with tab2:
                        st.markdown("### 🧠 NLP Entity Extraction")
                        
                        if nlp_result and nlp_result['status'] == 'success':
                            entities = nlp_result['entities']
                            
                            # Summary metrics
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.metric("Entities Found", entities['summary']['total_entities_found'])
                            with col2:
                                st.metric("OCR Confidence", f"{nlp_result['ocr_confidence']:.1f}%")
                            with col3:
                                has_financial = "✅ Yes" if entities['summary']['has_financial_info'] else "❌ No"
                                st.metric("Financial Info", has_financial)
                            
                            # Identification section
                            st.markdown("#### 🆔 Identification Numbers")
                            col1, col2 = st.columns(2)
                            with col1:
                                st.markdown("**PAN Numbers:**")
                                if entities['pan_numbers']:
                                    for pan in entities['pan_numbers']:
                                        st.success(f"✅ {pan}")
                                else:
                                    st.info("No PAN found")
                            
                            with col2:
                                st.markdown("**GSTIN Numbers:**")
                                if entities['gstin_numbers']:
                                    for gstin in entities['gstin_numbers']:
                                        st.success(f"✅ {gstin}")
                                else:
                                    st.info("No GSTIN found")
                            
                            # Document information
                            st.markdown("#### 📋 Document Information")
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.markdown("**Invoice Numbers:**")
                                if entities['invoice_numbers']:
                                    for inv in entities['invoice_numbers']:
                                        st.info(f"📄 {inv}")
                                else:
                                    st.warning("No invoice number found")
                            
                            with col2:
                                st.markdown("**Dates:**")
                                if entities['dates']:
                                    for date in entities['dates']:
                                        st.info(f"📅 {date}")
                                else:
                                    st.warning("No dates found")
                            
                            with col3:
                                st.markdown("**Document Type:**")
                                doc_type = entities['document_type']
                                if doc_type != 'Unknown':
                                    st.success(f"🏷️ {doc_type}")
                                else:
                                    st.warning("Could not classify")
                            
                            # Financial information
                            st.markdown("#### 💰 Financial Information")
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                st.markdown("**Tax Rates:**")
                                if entities['gst_rate'] is not None:
                                    st.success(f"GST: {entities['gst_rate']}%")
                                else:
                                    st.info("GST: Not specified")
                                
                                if entities['tds_rate'] is not None:
                                    st.success(f"TDS: {entities['tds_rate']}%")
                                else:
                                    st.info("TDS: Not specified")
                            
                            with col2:
                                st.markdown("**Amounts Found:**")
                                if entities['amounts']:
                                    st.info(f"Count: {len(entities['amounts'])}")
                                    amounts_str = ", ".join([f"₹{amt:,.2f}" for amt in entities['amounts'][:5]])
                                    st.write(amounts_str)
                                    if len(entities['amounts']) > 5:
                                        st.caption(f"... and {len(entities['amounts']) - 5} more")
                                else:
                                    st.warning("No amounts found")
                            
                            # Contact information
                            st.markdown("#### 📞 Contact Information")
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.markdown("**Email:**")
                                if entities['emails']:
                                    for email in entities['emails']:
                                        st.info(f"📧 {email}")
                                else:
                                    st.info("No email found")
                            
                            with col2:
                                st.markdown("**Phone:**")
                                if entities['phone_numbers']:
                                    for phone in entities['phone_numbers']:
                                        st.info(f"📱 {phone}")
                                else:
                                    st.info("No phone found")
                            
                            with col3:
                                st.markdown("**PIN Code:**")
                                if entities['pincodes']:
                                    for pin in entities['pincodes']:
                                        st.info(f"📍 {pin}")
                                else:
                                    st.info("No PIN code found")
                        else:
                            st.error("❌ Entity extraction failed")
                    
                    # ========== TAB 3: DOCUMENT CLASSIFICATION ==========
                    with tab3:
                        st.markdown("### 🏷️ Document Classification")
                        
                        if nlp_result and nlp_result['status'] == 'success':
                            entities = nlp_result['entities']
                            
                            # Classify document
                            classification = classify_document_type(entities)
                            
                            # Display classification
                            col1, col2 = st.columns(2)
                            with col1:
                                doc_type = classification['document_type']
                                if doc_type == 'Invoice':
                                    st.success(f"📄 **Document Type:** {doc_type}")
                                elif doc_type == 'Service_Bill':
                                    st.success(f"🔧 **Document Type:** Service Bill")
                                elif doc_type == 'Rental_Agreement':
                                    st.success(f"🏠 **Document Type:** Rental Agreement")
                                elif doc_type == 'Utility_Bill':
                                    st.success(f"⚡ **Document Type:** Utility Bill")
                                elif doc_type == 'Travel_Receipt':
                                    st.success(f"✈️ **Document Type:** Travel Receipt")
                                else:
                                    st.warning(f"❓ **Document Type:** {doc_type}")
                            
                            with col2:
                                confidence = classification['confidence'] * 100
                                st.metric("Classification Confidence", f"{confidence:.1f}%")
                            
                            # Classification criteria
                            st.markdown("#### Classification Criteria")
                            criteria_data = {
                                'Criterion': [
                                    'Invoice Number Found',
                                    'GSTIN Present',
                                    'PAN Present',
                                    'Multiple Amounts',
                                    'Tax Information'
                                ],
                                'Status': [
                                    '✅' if entities['invoice_numbers'] else '❌',
                                    '✅' if entities['gstin_numbers'] else '❌',
                                    '✅' if entities['pan_numbers'] else '❌',
                                    '✅' if len(entities['amounts']) >= 2 else '❌',
                                    '✅' if (entities['gst_rate'] or entities['tds_rate']) else '❌'
                                ]
                            }
                            st.table(pd.DataFrame(criteria_data))
                            
                            # Create structured record
                            st.markdown("#### 📊 Structured Record")
                            record = nlp.create_structured_record(entities)
                            
                            record_df = pd.DataFrame([record]).T
                            record_df.columns = ['Value']
                            st.dataframe(record_df, use_container_width=True)
                            
                            # Download structured data
                            csv_data = pd.DataFrame([record]).to_csv(index=False)
                            st.download_button(
                                label="📥 Download Structured Data",
                                data=csv_data,
                                file_name=f"{uploaded_file.name}_structured.csv",
                                mime="text/csv"
                            )
                        else:
                            st.error("❌ Classification failed - no entities extracted")
                    
                    # ========== TAB 4: COMPLIANCE CHECK ==========
                    with tab4:
                        st.markdown("### ✅ Compliance Validation")
                        
                        if nlp_result and nlp_result['status'] == 'success':
                            entities = nlp_result['entities']
                            record = nlp.create_structured_record(entities)
                            
                            # Validate data
                            validation = validate_transaction_data(record)
                            
                            # Overall status
                            if validation['is_valid']:
                                st.success("✅ **All compliance checks passed!**")
                            else:
                                st.error(f"❌ **{validation['issue_count']} compliance issue(s) found**")
                            
                            # Validation summary
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                status = "✅ Compliant" if validation['is_valid'] else "❌ Non-Compliant"
                                st.metric("Status", status)
                            with col2:
                                st.metric("Issues Found", validation['issue_count'])
                            with col3:
                                score = max(0, 100 - (validation['issue_count'] * 20))
                                st.metric("Compliance Score", f"{score}%")
                            
                            # Detailed validation results
                            st.markdown("#### 📋 Validation Results")
                            
                            # Check each rule
                            checks = [
                                {
                                    'rule': 'Required Fields',
                                    'status': '✅ Pass' if 'Transaction_Amount' in record else '❌ Fail',
                                    'details': 'All required fields present' if 'Transaction_Amount' in record else 'Missing required fields'
                                },
                                {
                                    'rule': 'GST Rate Validation',
                                    'status': '✅ Pass' if record.get('GST_Rate_%') in [0, 5, 12, 18, 28, None] else '❌ Fail',
                                    'details': f"Rate: {record.get('GST_Rate_%', 'N/A')}%"
                                },
                                {
                                    'rule': 'TDS Rate Validation',
                                    'status': '✅ Pass' if record.get('TDS_Rate_%') in [0, 1, 2, 5, 10, 20, None] else '❌ Fail',
                                    'details': f"Rate: {record.get('TDS_Rate_%', 'N/A')}%"
                                },
                                {
                                    'rule': 'Amount Range Check',
                                    'status': '✅ Pass' if (record.get('Transaction_Amount', 0) >= 0 and record.get('Transaction_Amount', 0) <= 10000000) else '⚠️ Review',
                                    'details': f"Amount: ₹{record.get('Transaction_Amount', 0):,.2f}"
                                },
                                {
                                    'rule': 'Identification Present',
                                    'status': '✅ Pass' if (entities['pan_numbers'] or entities['gstin_numbers']) else '⚠️ Warning',
                                    'details': f"PAN: {len(entities['pan_numbers'])}, GSTIN: {len(entities['gstin_numbers'])}"
                                }
                            ]
                            
                            check_df = pd.DataFrame(checks)
                            st.dataframe(check_df, use_container_width=True, hide_index=True)
                            
                            # Issues detail
                            if validation['issues']:
                                st.markdown("#### ⚠️ Issues Detected")
                                for i, issue in enumerate(validation['issues'], 1):
                                    st.warning(f"{i}. {issue}")
                            
                            # Recommendations
                            st.markdown("#### 💡 Recommendations")
                            recommendations = []
                            
                            if not entities['pan_numbers'] and not entities['gstin_numbers']:
                                recommendations.append("Add PAN or GSTIN for better compliance tracking")
                            
                            if not entities['invoice_numbers']:
                                recommendations.append("Include invoice number for proper documentation")
                            
                            if not entities['dates']:
                                recommendations.append("Add transaction date for accurate record keeping")
                            
                            if record.get('Transaction_Amount', 0) == 0:
                                recommendations.append("Verify transaction amount is correctly extracted")
                            
                            if recommendations:
                                for rec in recommendations:
                                    st.info(f"💡 {rec}")
                            else:
                                st.success("✅ No additional recommendations")
                            
                            # Action buttons
                            st.markdown("#### 🎯 Next Actions")
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                if st.button("✅ Approve Document"):
                                    st.success("Document approved for filing")
                            
                            with col2:
                                if st.button("⚠️ Flag for Review"):
                                    st.warning("Document flagged for manual review")
                            
                            with col3:
                                if st.button("❌ Reject Document"):
                                    st.error("Document rejected")
                        
                        else:
                            st.error("❌ Cannot perform compliance check - entity extraction failed")
            
            else:
                st.warning(f"⚠️ Unsupported file type: {file_type}")
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #666; padding: 1rem;'>
            <p>AI-Driven Tax Automation System | Developed for BITS Pilani WILP | © 2025</p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
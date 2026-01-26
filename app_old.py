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

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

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
        
        st.info("💡 Upload financial documents for automated processing and classification")
        
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=['csv', 'xlsx', 'pdf', 'jpg', 'png'],
            help="Upload invoices, receipts, or transaction data"
        )
        
        if uploaded_file is not None:
            st.success(f"✅ File uploaded: {uploaded_file.name}")
            
            # Process based on file type
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
                st.markdown("#### Preview")
                st.dataframe(df.head(), use_container_width=True)
                
                st.markdown("#### Data Summary")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Records", len(df))
                with col2:
                    st.metric("Columns", len(df.columns))
                with col3:
                    st.metric("Missing Values", df.isnull().sum().sum())
            
            elif uploaded_file.name.endswith('.xlsx'):
                df = pd.read_excel(uploaded_file)
                st.markdown("#### Preview")
                st.dataframe(df.head(), use_container_width=True)
            
            else:
                st.info("📄 Document uploaded successfully. OCR processing would be applied here.")
                st.markdown("""
                **Next Steps:**
                1. OCR extraction (Tesseract/AWS Textract)
                2. Document classification
                3. Data validation
                4. Compliance check
                """)
    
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

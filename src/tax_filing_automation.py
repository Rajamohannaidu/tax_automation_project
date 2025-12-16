"""
Tax Filing Automation Module
Generates automated tax filing summaries and reports
"""

import pandas as pd
import numpy as np
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph,
    Spacer, PageBreak, Image
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import warnings
warnings.filterwarnings('ignore')


class TaxFilingAutomation:
    """
    Automated tax filing and report generation system
    """
    
    def __init__(self, data_path=None):
        """
        Initialize tax filing automation
        
        Args:
            data_path (str): Path to processed data
        """
        self.data_path = data_path
        self.data = None
        self.tax_summary = {}
        
    def load_data(self):
        """Load processed data"""
        if self.data_path:
            self.data = pd.read_csv(self.data_path)
            self.data['Transaction_Date'] = pd.to_datetime(self.data['Transaction_Date'])
            print(f"Data loaded: {self.data.shape}")
        return self.data
    
    def calculate_tax_summary(self, financial_year='2023-24'):
        """
        Calculate comprehensive tax summary
        
        Args:
            financial_year (str): Financial year for reporting
        """
        print("\n" + "="*60)
        print(f"CALCULATING TAX SUMMARY FOR FY {financial_year}")
        print("="*60)
        
        # Overall statistics
        self.tax_summary = {
            'Financial_Year': financial_year,
            'Total_Transactions': len(self.data),
            'Total_Transaction_Amount': self.data['Transaction_Amount'].sum(),
            'Total_GST_Collected': self.data['GST_Amount'].sum(),
            'Total_TDS_Deducted': self.data['TDS_Amount'].sum(),
            'Total_Net_Amount': self.data['Net_Amount'].sum(),
            'Compliant_Transactions': self.data['Compliance_Binary'].sum(),
            'Non_Compliant_Transactions': len(self.data) - self.data['Compliance_Binary'].sum(),
            'Compliance_Rate': self.data['Compliance_Binary'].mean() * 100,
            'Average_Transaction_Amount': self.data['Transaction_Amount'].mean(),
            'Median_Transaction_Amount': self.data['Transaction_Amount'].median(),
            'Total_Tax_Liability': self.data['Total_Tax_Amount'].sum()
        }
        
        # Income type breakdown
        income_summary = self.data.groupby('Income_Type').agg({
            'Transaction_Amount': 'sum',
            'GST_Amount': 'sum',
            'TDS_Amount': 'sum',
            'Record_ID': 'count'
        }).round(2)
        income_summary.columns = ['Total_Amount', 'GST', 'TDS', 'Count']
        self.tax_summary['Income_Breakdown'] = income_summary
        
        # Expense category breakdown
        expense_summary = self.data.groupby('Expense_Category').agg({
            'Transaction_Amount': 'sum',
            'GST_Amount': 'sum',
            'TDS_Amount': 'sum',
            'Record_ID': 'count'
        }).round(2)
        expense_summary.columns = ['Total_Amount', 'GST', 'TDS', 'Count']
        self.tax_summary['Expense_Breakdown'] = expense_summary
        
        # Monthly breakdown
        self.data['Month_Year'] = self.data['Transaction_Date'].dt.to_period('M')
        monthly_summary = self.data.groupby('Month_Year').agg({
            'Transaction_Amount': 'sum',
            'GST_Amount': 'sum',
            'TDS_Amount': 'sum',
            'Record_ID': 'count'
        }).round(2)
        monthly_summary.columns = ['Total_Amount', 'GST', 'TDS', 'Count']
        self.tax_summary['Monthly_Breakdown'] = monthly_summary
        
        # Deduction section summary
        deduction_summary = self.data.groupby('Deduction_Section').agg({
            'Transaction_Amount': 'sum',
            'TDS_Amount': 'sum',
            'Record_ID': 'count'
        }).round(2)
        deduction_summary.columns = ['Total_Amount', 'TDS', 'Count']
        self.tax_summary['Deduction_Summary'] = deduction_summary
        
        # Print summary
        print("\nOverall Tax Summary:")
        for key, value in self.tax_summary.items():
            if not isinstance(value, pd.DataFrame):
                print(f"{key}: {value}")
        
        return self.tax_summary
    
    def generate_visual_reports(self, output_dir='outputs'):
        """Generate visual tax reports"""
        print("\nGenerating visual reports...")
        
        # 1. Income vs Expense Pie Charts
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        
        # Income breakdown
        income_data = self.data['Income_Type'].value_counts()
        axes[0].pie(
            income_data.values,
            labels=income_data.index,
            autopct='%1.1f%%',
            startangle=90,
            colors=sns.color_palette('Set2')
        )
        axes[0].set_title('Income Type Distribution', fontsize=14, fontweight='bold')
        
        # Expense breakdown
        expense_data = self.data['Expense_Category'].value_counts()
        axes[1].pie(
            expense_data.values,
            labels=expense_data.index,
            autopct='%1.1f%%',
            startangle=90,
            colors=sns.color_palette('Set3')
        )
        axes[1].set_title('Expense Category Distribution', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(f'{output_dir}/income_expense_distribution.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 2. Monthly Tax Trend
        fig, ax = plt.subplots(figsize=(14, 6))
        monthly_data = self.tax_summary['Monthly_Breakdown']
        
        x = range(len(monthly_data))
        width = 0.25
        
        ax.bar([i - width for i in x], monthly_data['Total_Amount']/1000, 
               width, label='Transaction Amount (₹K)', color='steelblue')
        ax.bar(x, monthly_data['GST']/1000, 
               width, label='GST (₹K)', color='orange')
        ax.bar([i + width for i in x], monthly_data['TDS']/1000, 
               width, label='TDS (₹K)', color='green')
        
        ax.set_xlabel('Month', fontsize=12)
        ax.set_ylabel('Amount (₹ Thousands)', fontsize=12)
        ax.set_title('Monthly Tax Trend Analysis', fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels([str(m) for m in monthly_data.index], rotation=45, ha='right')
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f'{output_dir}/monthly_tax_trend.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 3. Compliance Analysis
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        
        # Compliance rate
        compliance_data = self.data['Compliance_Flag'].value_counts()
        axes[0].bar(
            compliance_data.index,
            compliance_data.values,
            color=['#2ecc71', '#e74c3c']
        )
        axes[0].set_ylabel('Number of Transactions', fontsize=12)
        axes[0].set_title('Compliance Status', fontsize=14, fontweight='bold')
        axes[0].grid(axis='y', alpha=0.3)
        
        # Add value labels
        for i, v in enumerate(compliance_data.values):
            axes[0].text(i, v + 50, str(v), ha='center', va='bottom', fontweight='bold')
        
        # Tax burden by income type
        tax_burden = self.data.groupby('Income_Type')['Tax_Burden_Ratio'].mean()
        axes[1].barh(tax_burden.index, tax_burden.values, color='coral')
        axes[1].set_xlabel('Average Tax Burden Ratio', fontsize=12)
        axes[1].set_title('Tax Burden by Income Type', fontsize=14, fontweight='bold')
        axes[1].grid(axis='x', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f'{output_dir}/compliance_analysis.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 4. High-value transactions
        fig, ax = plt.subplots(figsize=(12, 6))
        
        high_value = self.data.nlargest(20, 'Transaction_Amount')
        
        ax.bar(
            range(len(high_value)),
            high_value['Transaction_Amount']/1000,
            color='darkblue',
            alpha=0.7
        )
        ax.set_xlabel('Transaction Index', fontsize=12)
        ax.set_ylabel('Transaction Amount (₹ Thousands)', fontsize=12)
        ax.set_title('Top 20 High-Value Transactions', fontsize=14, fontweight='bold')
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f'{output_dir}/high_value_transactions.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"Visual reports saved to {output_dir}/")
    
    def generate_pdf_report(self, output_path='outputs/tax_filing_report.pdf'):
        """Generate comprehensive PDF report"""
        print("\nGenerating PDF tax filing report...")
        
        # Create PDF document
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1f4788'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2c5aa0'),
            spaceAfter=12,
            spaceBefore=12
        )
        
        # Title
        story.append(Paragraph("TAX FILING SUMMARY REPORT", title_style))
        story.append(Paragraph(
            f"Financial Year: {self.tax_summary['Financial_Year']}",
            styles['Normal']
        ))
        story.append(Paragraph(
            f"Generated on: {datetime.now().strftime('%B %d, %Y')}",
            styles['Normal']
        ))
        story.append(Spacer(1, 0.5*inch))
        
        # Executive Summary
        story.append(Paragraph("EXECUTIVE SUMMARY", heading_style))
        
        summary_data = [
            ['Metric', 'Value'],
            ['Total Transactions', f"{self.tax_summary['Total_Transactions']:,}"],
            ['Total Transaction Amount', f"₹{self.tax_summary['Total_Transaction_Amount']:,.2f}"],
            ['Total GST Collected', f"₹{self.tax_summary['Total_GST_Collected']:,.2f}"],
            ['Total TDS Deducted', f"₹{self.tax_summary['Total_TDS_Deducted']:,.2f}"],
            ['Total Tax Liability', f"₹{self.tax_summary['Total_Tax_Liability']:,.2f}"],
            ['Compliance Rate', f"{self.tax_summary['Compliance_Rate']:.2f}%"],
            ['Compliant Transactions', f"{self.tax_summary['Compliant_Transactions']:,}"],
            ['Non-Compliant Transactions', f"{self.tax_summary['Non_Compliant_Transactions']:,}"]
        ]
        
        summary_table = Table(summary_data, colWidths=[3*inch, 2.5*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5aa0')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Income Breakdown
        story.append(Paragraph("INCOME TYPE BREAKDOWN", heading_style))
        
        income_df = self.tax_summary['Income_Breakdown'].reset_index()
        income_data = [['Income Type', 'Total Amount', 'GST', 'TDS', 'Count']]
        
        for _, row in income_df.iterrows():
            income_data.append([
                row['Income_Type'],
                f"₹{row['Total_Amount']:,.2f}",
                f"₹{row['GST']:,.2f}",
                f"₹{row['TDS']:,.2f}",
                str(int(row['Count']))
            ])
        
        income_table = Table(income_data, colWidths=[1.5*inch, 1.5*inch, 1.2*inch, 1.2*inch, 0.8*inch])
        income_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5aa0')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
        ]))
        
        story.append(income_table)
        story.append(PageBreak())
        
        # Expense Breakdown
        story.append(Paragraph("EXPENSE CATEGORY BREAKDOWN", heading_style))
        
        expense_df = self.tax_summary['Expense_Breakdown'].reset_index()
        expense_data = [['Expense Category', 'Total Amount', 'GST', 'TDS', 'Count']]
        
        for _, row in expense_df.iterrows():
            expense_data.append([
                row['Expense_Category'],
                f"₹{row['Total_Amount']:,.2f}",
                f"₹{row['GST']:,.2f}",
                f"₹{row['TDS']:,.2f}",
                str(int(row['Count']))
            ])
        
        expense_table = Table(expense_data, colWidths=[1.5*inch, 1.5*inch, 1.2*inch, 1.2*inch, 0.8*inch])
        expense_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5aa0')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
        ]))
        
        story.append(expense_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Recommendations
        story.append(Paragraph("RECOMMENDATIONS", heading_style))
        
        recommendations = [
            f"• Compliance rate is {self.tax_summary['Compliance_Rate']:.1f}%. Focus on improving non-compliant transactions.",
            f"• Total tax liability: ₹{self.tax_summary['Total_Tax_Liability']:,.2f}. Ensure timely payment.",
            "• Review high-value transactions for accuracy and proper documentation.",
            "• Implement automated validation checks for future transactions.",
            "• Regular reconciliation of GST and TDS amounts is recommended."
        ]
        
        for rec in recommendations:
            story.append(Paragraph(rec, styles['Normal']))
            story.append(Spacer(1, 0.1*inch))
        
        # Build PDF
        doc.build(story)
        print(f"PDF report saved to: {output_path}")
    
    def export_filing_templates(self, output_dir='outputs'):
        """Export tax filing templates in Excel format"""
        print("\nExporting tax filing templates...")
        
        # GST Filing Template
        gst_template = self.data[[
            'Invoice_Number', 'Transaction_Date', 'Transaction_Amount',
            'GST_Rate_%', 'GST_Amount', 'GSTIN', 'Expense_Category'
        ]].copy()
        gst_template.to_excel(
            f'{output_dir}/GST_Filing_Template.xlsx',
            index=False,
            sheet_name='GST_Details'
        )
        
        # TDS Filing Template
        tds_template = self.data[[
            'Invoice_Number', 'Transaction_Date', 'Transaction_Amount',
            'TDS_Rate_%', 'TDS_Amount', 'PAN', 'Deduction_Section'
        ]].copy()
        tds_template.to_excel(
            f'{output_dir}/TDS_Filing_Template.xlsx',
            index=False,
            sheet_name='TDS_Details'
        )
        
        # Income Tax Filing Template
        income_tax_template = self.data.groupby('Income_Type').agg({
            'Transaction_Amount': 'sum',
            'TDS_Amount': 'sum',
            'GST_Amount': 'sum',
            'Net_Amount': 'sum'
        }).reset_index()
        income_tax_template.to_excel(
            f'{output_dir}/Income_Tax_Filing_Template.xlsx',
            index=False,
            sheet_name='Income_Summary'
        )
        
        print(f"Filing templates exported to {output_dir}/")
    
    def generate_compliance_alerts(self, output_path='outputs/compliance_alerts.csv'):
        """Generate alerts for non-compliant transactions"""
        print("\nGenerating compliance alerts...")
        
        # Check if Is_Anomaly column exists
        has_anomaly = 'Is_Anomaly' in self.data.columns
        
        # Select columns for alerts
        alert_columns = [
            'Record_ID', 'Invoice_Number', 'Transaction_Date',
            'Transaction_Amount', 'Compliance_Flag'
        ]
        
        # Add optional columns if they exist
        if 'Net_Amount_Mismatch' in self.data.columns:
            alert_columns.append('Net_Amount_Mismatch')
        if has_anomaly:
            alert_columns.append('Is_Anomaly')
        
        # Filter non-compliant transactions
        alerts = self.data[self.data['Compliance_Binary'] == 0][alert_columns].copy()
        
        # Add alert priority
        alerts['Priority'] = 'High'
        alerts.loc[alerts['Transaction_Amount'] < 50000, 'Priority'] = 'Medium'
        alerts.loc[alerts['Transaction_Amount'] < 10000, 'Priority'] = 'Low'
        
        alerts.to_csv(output_path, index=False)
        print(f"Compliance alerts saved to: {output_path}")
        print(f"Total alerts: {len(alerts)}")
        
        return alerts


def main():
    """Main execution function"""
    # Initialize automation system
    automation = TaxFilingAutomation('data/processed_tax_data.csv')
    
    # Load data
    automation.load_data()
    
    # Calculate tax summary
    automation.calculate_tax_summary()
    
    # Generate visual reports
    automation.generate_visual_reports()
    
    # Generate PDF report
    automation.generate_pdf_report()
    
    # Export filing templates
    automation.export_filing_templates()
    
    # Generate compliance alerts
    automation.generate_compliance_alerts()
    
    print("\n" + "="*60)
    print("TAX FILING AUTOMATION COMPLETED SUCCESSFULLY")
    print("="*60)
    
    return automation


if __name__ == "__main__":
    automation = main()

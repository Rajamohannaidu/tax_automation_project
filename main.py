"""
Main Pipeline Execution Script
Orchestrates the entire tax automation workflow
"""

import os
import sys
import warnings
warnings.filterwarnings('ignore')

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.data_preprocessing import TaxDataPreprocessor
from src.document_classification import DocumentClassifier
from src.compliance_validation import ComplianceValidator
from src.tax_filing_automation import TaxFilingAutomation


def create_output_directories():
    """Create necessary output directories"""
    directories = ['data', 'models', 'outputs', 'logs']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    print("Output directories created successfully")


def run_complete_pipeline():
    """
    Execute the complete tax automation pipeline
    """
    print("\n" + "="*80)
    print(" "*20 + "TAX FILING AUTOMATION SYSTEM")
    print(" "*15 + "AI-Driven Data Compliance & Filing")
    print("="*80 + "\n")
    
    # Create directories
    create_output_directories()
    
    # ========== STEP 1: DATA PREPROCESSING ==========
    print("\n" + "="*80)
    print("STEP 1: DATA PREPROCESSING")
    print("="*80)
    
    preprocessor = TaxDataPreprocessor('data/tax_data.csv')
    preprocessor.load_data()
    preprocessor.exploratory_analysis()
    preprocessor.clean_data()
    preprocessor.feature_engineering()
    preprocessor.encode_categorical_features()
    X, y = preprocessor.prepare_modeling_data()
    preprocessor.save_processed_data('data/processed_tax_data.csv')
    
    print("\n✓ Data preprocessing completed successfully")
    
    # ========== STEP 2: DOCUMENT CLASSIFICATION ==========
    print("\n" + "="*80)
    print("STEP 2: DOCUMENT CLASSIFICATION")
    print("="*80)
    
    classifier = DocumentClassifier('data/processed_tax_data.csv')
    classifier.load_data()
    classifier.create_document_types()
    classifier.prepare_features()
    classifier.train_models()
    classifier.generate_classification_reports()
    classifier.plot_confusion_matrices()
    classifier.plot_model_comparison()
    best_doc_model = classifier.save_best_model()
    
    print(f"\n✓ Document classification completed successfully")
    print(f"✓ Best model: {best_doc_model}")
    
    # ========== STEP 3: COMPLIANCE VALIDATION ==========
    print("\n" + "="*80)
    print("STEP 3: COMPLIANCE VALIDATION & ANOMALY DETECTION")
    print("="*80)
    
    validator = ComplianceValidator('data/processed_tax_data.csv')
    validator.load_data()
    validator.rule_based_validation()
    validator.prepare_features()
    validator.train_compliance_models()
    validator.train_anomaly_detector()
    validator.generate_compliance_reports()
    validator.plot_feature_importance()
    validator.plot_roc_curves()
    validator.plot_anomaly_analysis()
    validator.save_models()
    compliance_summary = validator.generate_compliance_summary()
    
    print("\n✓ Compliance validation completed successfully")
    
    # ========== STEP 4: TAX FILING AUTOMATION ==========
    print("\n" + "="*80)
    print("STEP 4: TAX FILING AUTOMATION & REPORT GENERATION")
    print("="*80)
    
    automation = TaxFilingAutomation('data/processed_tax_data.csv')
    automation.load_data()
    tax_summary = automation.calculate_tax_summary()
    automation.generate_visual_reports()
    automation.generate_pdf_report()
    automation.export_filing_templates()
    alerts = automation.generate_compliance_alerts()
    
    print("\n✓ Tax filing automation completed successfully")
    
    # ========== FINAL SUMMARY ==========
    print("\n" + "="*80)
    print("PIPELINE EXECUTION SUMMARY")
    print("="*80)
    
    print("\n📊 Data Statistics:")
    print(f"   • Total records processed: {len(preprocessor.data):,}")
    print(f"   • Features engineered: {len([col for col in preprocessor.data.columns if col not in preprocessor.data.columns[:15]])}")
    print(f"   • Data quality: {(1 - preprocessor.data.isnull().sum().sum()/(preprocessor.data.shape[0]*preprocessor.data.shape[1]))*100:.2f}%")
    
    print("\n🎯 Classification Results:")
    print(f"   • Document types classified: 5")
    print(f"   • Best model accuracy: {max([r['accuracy'] for r in classifier.results.values()])*100:.2f}%")
    
    print("\n✅ Compliance Validation:")
    print(f"   • Compliance rate: {tax_summary['Compliance_Rate']:.2f}%")
    print(f"   • Compliant transactions: {tax_summary['Compliant_Transactions']:,}")
    print(f"   • Anomalies detected: {validator.data['Is_Anomaly'].sum():,}")
    print(f"   • Compliance alerts generated: {len(alerts):,}")
    
    print("\n💰 Tax Summary:")
    print(f"   • Total transaction amount: ₹{tax_summary['Total_Transaction_Amount']:,.2f}")
    print(f"   • Total GST collected: ₹{tax_summary['Total_GST_Collected']:,.2f}")
    print(f"   • Total TDS deducted: ₹{tax_summary['Total_TDS_Deducted']:,.2f}")
    print(f"   • Total tax liability: ₹{tax_summary['Total_Tax_Liability']:,.2f}")
    
    print("\n📁 Generated Outputs:")
    print("   • Processed data: data/processed_tax_data.csv")
    print("   • Models saved: models/")
    print("   • Visualizations: outputs/*.png")
    print("   • PDF report: outputs/tax_filing_report.pdf")
    print("   • Filing templates: outputs/*_Template.xlsx")
    print("   • Compliance summary: outputs/compliance_summary.csv")
    print("   • Compliance alerts: outputs/compliance_alerts.csv")
    
    print("\n" + "="*80)
    print(" "*25 + "✓ PIPELINE COMPLETED SUCCESSFULLY")
    print("="*80 + "\n")
    
    return {
        'preprocessor': preprocessor,
        'classifier': classifier,
        'validator': validator,
        'automation': automation,
        'tax_summary': tax_summary
    }


if __name__ == "__main__":
    try:
        results = run_complete_pipeline()
        print("\n🎉 All processes completed successfully!")
        print("📊 Check the 'outputs' folder for generated reports and visualizations")
        print("🤖 Check the 'models' folder for trained ML models")
        
    except Exception as e:
        print(f"\n❌ Error occurred during pipeline execution: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

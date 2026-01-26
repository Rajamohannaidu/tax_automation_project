"""
Integrated Pipeline Module
Orchestrates the end-to-end workflow of the tax automation system
Coordinates data ingestion, preprocessing, classification, validation,
anomaly detection, and report generation
"""

import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional
import warnings
warnings.filterwarnings('ignore')

# Import all modules
from document_loader import DocumentLoader
from ocr_processing import OCRProcessor
from nlp_extraction import NLPExtractor


class IntegratedTaxPipeline:
    """
    Complete end-to-end tax automation pipeline
    Integrates all modules into a unified workflow
    """
    
    def __init__(self, output_dir: str = 'outputs'):
        """
        Initialize the integrated pipeline
        
        Args:
            output_dir (str): Directory for output files
        """
        self.output_dir = output_dir
        self.create_directories()
        
        # Initialize components
        self.document_loader = DocumentLoader()
        self.ocr_processor = OCRProcessor()
        self.nlp_extractor = NLPExtractor(use_spacy=False)
        
        # Pipeline state
        self.raw_data = None
        self.processed_data = None
        self.classified_data = None
        self.validated_data = None
        self.final_results = None
        
        # Statistics
        self.stats = {
            'total_documents': 0,
            'successful_loads': 0,
            'failed_loads': 0,
            'total_records': 0,
            'compliant_records': 0,
            'non_compliant_records': 0,
            'anomalies_detected': 0
        }
    
    def create_directories(self):
        """Create necessary output directories"""
        directories = [
            self.output_dir,
            os.path.join(self.output_dir, 'data'),
            os.path.join(self.output_dir, 'models'),
            os.path.join(self.output_dir, 'reports'),
            os.path.join(self.output_dir, 'visualizations'),
            os.path.join(self.output_dir, 'logs')
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
    
    def log_step(self, step_name: str, status: str = 'START'):
        """Log pipeline step"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"\n{'='*70}")
        print(f"[{timestamp}] {status}: {step_name}")
        print(f"{'='*70}")
    
    def ingest_documents(self, input_path: str, 
                        is_directory: bool = False) -> pd.DataFrame:
        """
        Step 1: Ingest documents from various sources
        
        Args:
            input_path (str): Path to file or directory
            is_directory (bool): Whether input is a directory
            
        Returns:
            pd.DataFrame with ingested data
        """
        self.log_step("Document Ingestion", "START")
        
        try:
            if is_directory:
                result = self.document_loader.load_directory(
                    input_path, 
                    recursive=True,
                    combine=True
                )
            else:
                result = self.document_loader.load_document(input_path)
                if result['status'] == 'success':
                    result['combined_data'] = result['data']
            
            if result['status'] == 'success' and 'combined_data' in result:
                self.raw_data = result['combined_data']
                self.stats['total_documents'] = len(result.get('individual_results', [1]))
                self.stats['successful_loads'] = self.stats['total_documents']
                self.stats['total_records'] = len(self.raw_data)
                
                print(f"\n✓ Ingestion successful")
                print(f"  Documents loaded: {self.stats['total_documents']}")
                print(f"  Total records: {self.stats['total_records']}")
                
                # Save raw data
                output_path = os.path.join(self.output_dir, 'data', 'raw_data.csv')
                self.raw_data.to_csv(output_path, index=False)
                print(f"  Raw data saved: {output_path}")
                
                self.log_step("Document Ingestion", "COMPLETE")
                return self.raw_data
            else:
                print(f"✗ Ingestion failed: {result.get('error', 'Unknown error')}")
                self.log_step("Document Ingestion", "FAILED")
                return pd.DataFrame()
                
        except Exception as e:
            print(f"✗ Error during ingestion: {str(e)}")
            self.log_step("Document Ingestion", "FAILED")
            return pd.DataFrame()
    
    def preprocess_data(self) -> pd.DataFrame:
        """
        Step 2: Clean and preprocess data
        
        Returns:
            pd.DataFrame with preprocessed data
        """
        self.log_step("Data Preprocessing", "START")
        
        if self.raw_data is None or self.raw_data.empty:
            print("✗ No data to preprocess")
            return pd.DataFrame()
        
        try:
            data = self.raw_data.copy()
            
            # Handle missing values
            print("\nHandling missing values...")
            numeric_cols = data.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                if data[col].isnull().sum() > 0:
                    data[col].fillna(data[col].median(), inplace=True)
            
            categorical_cols = data.select_dtypes(include=['object']).columns
            for col in categorical_cols:
                if data[col].isnull().sum() > 0:
                    data[col].fillna(data[col].mode()[0] if len(data[col].mode()) > 0 else 'Unknown', 
                                   inplace=True)
            
            # Feature engineering
            print("Performing feature engineering...")
            
            # Add date features if Transaction_Date exists
            if 'Transaction_Date' in data.columns:
                data['Transaction_Date'] = pd.to_datetime(data['Transaction_Date'], errors='coerce')
                data['Year'] = data['Transaction_Date'].dt.year
                data['Month'] = data['Transaction_Date'].dt.month
                data['Quarter'] = data['Transaction_Date'].dt.quarter
                data['Day_of_Week'] = data['Transaction_Date'].dt.dayofweek
            
            # Calculate financial ratios if amount columns exist
            if 'Transaction_Amount' in data.columns:
                if 'GST_Amount' in data.columns:
                    data['GST_to_Amount_Ratio'] = (
                        data['GST_Amount'] / (data['Transaction_Amount'] + 1)
                    )
                
                if 'TDS_Amount' in data.columns:
                    data['TDS_to_Amount_Ratio'] = (
                        data['TDS_Amount'] / (data['Transaction_Amount'] + 1)
                    )
                
                if 'GST_Amount' in data.columns and 'TDS_Amount' in data.columns:
                    data['Total_Tax_Amount'] = data['GST_Amount'] + data['TDS_Amount']
                    data['Tax_Burden_Ratio'] = (
                        data['Total_Tax_Amount'] / (data['Transaction_Amount'] + 1)
                    )
            
            # Add validation flags
            if all(col in data.columns for col in ['Transaction_Amount', 'GST_Amount', 'TDS_Amount', 'Net_Amount']):
                expected_net = (
                    data['Transaction_Amount'] + 
                    data['GST_Amount'] - 
                    data['TDS_Amount']
                )
                data['Net_Amount_Mismatch'] = (
                    np.abs(data['Net_Amount'] - expected_net) > 1.0
                ).astype(int)
            
            self.processed_data = data
            
            # Save processed data
            output_path = os.path.join(self.output_dir, 'data', 'processed_data.csv')
            self.processed_data.to_csv(output_path, index=False)
            
            print(f"\n✓ Preprocessing complete")
            print(f"  Features created: {len(data.columns)}")
            print(f"  Processed data saved: {output_path}")
            
            self.log_step("Data Preprocessing", "COMPLETE")
            return self.processed_data
            
        except Exception as e:
            print(f"✗ Error during preprocessing: {str(e)}")
            self.log_step("Data Preprocessing", "FAILED")
            import traceback
            traceback.print_exc()
            return pd.DataFrame()
    
    def classify_documents(self) -> pd.DataFrame:
        """
        Step 3: Classify documents (if needed)
        
        Returns:
            pd.DataFrame with document classifications
        """
        self.log_step("Document Classification", "START")
        
        if self.processed_data is None or self.processed_data.empty:
            print("✗ No processed data available")
            return pd.DataFrame()
        
        try:
            # If Document_Type already exists, skip classification
            if 'Document_Type' in self.processed_data.columns:
                print("✓ Document types already present")
                self.classified_data = self.processed_data.copy()
            else:
                # Classify based on Expense_Category or other features
                print("Classifying documents...")
                data = self.processed_data.copy()
                
                if 'Expense_Category' in data.columns:
                    doc_type_mapping = {
                        'Office Supplies': 'Invoice',
                        'Professional Fees': 'Service_Bill',
                        'Rent': 'Rental_Agreement',
                        'Utilities': 'Utility_Bill',
                        'Travel': 'Travel_Receipt'
                    }
                    data['Document_Type'] = data['Expense_Category'].map(doc_type_mapping)
                    data['Document_Type'].fillna('Unknown', inplace=True)
                else:
                    data['Document_Type'] = 'Unknown'
                
                self.classified_data = data
            
            # Document type distribution
            if 'Document_Type' in self.classified_data.columns:
                print("\nDocument Type Distribution:")
                print(self.classified_data['Document_Type'].value_counts())
            
            # Save classified data
            output_path = os.path.join(self.output_dir, 'data', 'classified_data.csv')
            self.classified_data.to_csv(output_path, index=False)
            
            print(f"\n✓ Classification complete")
            print(f"  Classified data saved: {output_path}")
            
            self.log_step("Document Classification", "COMPLETE")
            return self.classified_data
            
        except Exception as e:
            print(f"✗ Error during classification: {str(e)}")
            self.log_step("Document Classification", "FAILED")
            return pd.DataFrame()
    
    def validate_compliance(self) -> pd.DataFrame:
        """
        Step 4: Validate compliance
        
        Returns:
            pd.DataFrame with compliance validation results
        """
        self.log_step("Compliance Validation", "START")
        
        if self.classified_data is None or self.classified_data.empty:
            print("✗ No classified data available")
            return pd.DataFrame()
        
        try:
            data = self.classified_data.copy()
            
            # Initialize compliance flags
            data['Compliance_Issues'] = ''
            data['Compliance_Score'] = 100
            
            print("\nPerforming rule-based validation...")
            
            # Rule 1: Net Amount Validation
            if all(col in data.columns for col in ['Transaction_Amount', 'GST_Amount', 'TDS_Amount', 'Net_Amount']):
                expected_net = data['Transaction_Amount'] + data['GST_Amount'] - data['TDS_Amount']
                net_mismatch = np.abs(data['Net_Amount'] - expected_net) > 1.0
                
                data.loc[net_mismatch, 'Compliance_Issues'] += 'Net_Amount_Mismatch; '
                data.loc[net_mismatch, 'Compliance_Score'] -= 20
                
                print(f"  Net Amount Validation: {(~net_mismatch).sum()}/{len(data)} passed")
            
            # Rule 2: GST Rate Validation
            if 'GST_Rate_%' in data.columns:
                valid_gst_rates = [0, 5, 12, 18, 28]
                invalid_gst = ~data['GST_Rate_%'].isin(valid_gst_rates)
                
                data.loc[invalid_gst, 'Compliance_Issues'] += 'Invalid_GST_Rate; '
                data.loc[invalid_gst, 'Compliance_Score'] -= 15
                
                print(f"  GST Rate Validation: {(~invalid_gst).sum()}/{len(data)} passed")
            
            # Rule 3: TDS Rate Validation
            if 'TDS_Rate_%' in data.columns:
                valid_tds_rates = [0, 1, 2, 5, 10, 20]
                invalid_tds = ~data['TDS_Rate_%'].isin(valid_tds_rates)
                
                data.loc[invalid_tds, 'Compliance_Issues'] += 'Invalid_TDS_Rate; '
                data.loc[invalid_tds, 'Compliance_Score'] -= 15
                
                print(f"  TDS Rate Validation: {(~invalid_tds).sum()}/{len(data)} passed")
            
            # Rule 4: Amount Range Validation
            if 'Transaction_Amount' in data.columns:
                invalid_amount = (data['Transaction_Amount'] < 0) | (data['Transaction_Amount'] > 1000000)
                
                data.loc[invalid_amount, 'Compliance_Issues'] += 'Invalid_Amount_Range; '
                data.loc[invalid_amount, 'Compliance_Score'] -= 10
                
                print(f"  Amount Range Validation: {(~invalid_amount).sum()}/{len(data)} passed")
            
            # Rule 5: Date Validation
            if 'Transaction_Date' in data.columns:
                future_dates = data['Transaction_Date'] > pd.Timestamp.now()
                
                data.loc[future_dates, 'Compliance_Issues'] += 'Future_Date; '
                data.loc[future_dates, 'Compliance_Score'] -= 25
                
                print(f"  Date Validation: {(~future_dates).sum()}/{len(data)} passed")
            
            # Final compliance flag
            data['Is_Compliant'] = data['Compliance_Score'] >= 80
            data['Compliance_Status'] = data['Is_Compliant'].map({True: 'Compliant', False: 'Non-Compliant'})
            
            # Update statistics
            self.stats['compliant_records'] = data['Is_Compliant'].sum()
            self.stats['non_compliant_records'] = (~data['Is_Compliant']).sum()
            
            self.validated_data = data
            
            # Save validated data
            output_path = os.path.join(self.output_dir, 'data', 'validated_data.csv')
            self.validated_data.to_csv(output_path, index=False)
            
            # Save compliance report
            compliance_report = data[~data['Is_Compliant']][
                ['Invoice_Number', 'Transaction_Amount', 'Compliance_Issues', 'Compliance_Score']
            ] if 'Invoice_Number' in data.columns else data[~data['Is_Compliant']]
            
            report_path = os.path.join(self.output_dir, 'reports', 'compliance_issues.csv')
            compliance_report.to_csv(report_path, index=False)
            
            print(f"\n✓ Validation complete")
            print(f"  Compliant records: {self.stats['compliant_records']}/{self.stats['total_records']}")
            print(f"  Compliance rate: {(self.stats['compliant_records']/self.stats['total_records']*100):.2f}%")
            print(f"  Validated data saved: {output_path}")
            print(f"  Issues report saved: {report_path}")
            
            self.log_step("Compliance Validation", "COMPLETE")
            return self.validated_data
            
        except Exception as e:
            print(f"✗ Error during validation: {str(e)}")
            self.log_step("Compliance Validation", "FAILED")
            import traceback
            traceback.print_exc()
            return pd.DataFrame()
    
    def detect_anomalies(self) -> pd.DataFrame:
        """
        Step 5: Detect anomalies
        
        Returns:
            pd.DataFrame with anomaly detection results
        """
        self.log_step("Anomaly Detection", "START")
        
        if self.validated_data is None or self.validated_data.empty:
            print("✗ No validated data available")
            return pd.DataFrame()
        
        try:
            from sklearn.ensemble import IsolationForest
            from sklearn.preprocessing import StandardScaler
            
            data = self.validated_data.copy()
            
            # Select numeric features for anomaly detection
            numeric_cols = data.select_dtypes(include=[np.number]).columns
            numeric_cols = [col for col in numeric_cols if col not in ['Year', 'Month', 'Quarter', 'Day_of_Week']]
            
            if len(numeric_cols) == 0:
                print("✗ No numeric features available for anomaly detection")
                return data
            
            print(f"\nUsing {len(numeric_cols)} features for anomaly detection")
            
            # Prepare features
            X = data[numeric_cols].fillna(0)
            
            # Scale features
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)
            
            # Train Isolation Forest
            iso_forest = IsolationForest(
                contamination=0.1,
                random_state=42,
                n_estimators=100
            )
            
            # Predict anomalies
            predictions = iso_forest.fit_predict(X_scaled)
            data['Is_Anomaly'] = (predictions == -1).astype(int)
            data['Anomaly_Score'] = iso_forest.score_samples(X_scaled)
            
            # Update statistics
            self.stats['anomalies_detected'] = data['Is_Anomaly'].sum()
            
            self.final_results = data
            
            # Save final results
            output_path = os.path.join(self.output_dir, 'data', 'final_results.csv')
            self.final_results.to_csv(output_path, index=False)
            
            # Save anomalies
            anomalies = data[data['Is_Anomaly'] == 1]
            anomaly_path = os.path.join(self.output_dir, 'reports', 'anomalies.csv')
            anomalies.to_csv(anomaly_path, index=False)
            
            print(f"\n✓ Anomaly detection complete")
            print(f"  Anomalies detected: {self.stats['anomalies_detected']}/{self.stats['total_records']}")
            print(f"  Anomaly rate: {(self.stats['anomalies_detected']/self.stats['total_records']*100):.2f}%")
            print(f"  Final results saved: {output_path}")
            print(f"  Anomalies saved: {anomaly_path}")
            
            self.log_step("Anomaly Detection", "COMPLETE")
            return self.final_results
            
        except Exception as e:
            print(f"✗ Error during anomaly detection: {str(e)}")
            self.log_step("Anomaly Detection", "FAILED")
            import traceback
            traceback.print_exc()
            return self.validated_data
    
    def generate_summary_report(self):
        """Generate final summary report"""
        self.log_step("Summary Report Generation", "START")
        
        try:
            report = []
            report.append("="*70)
            report.append("TAX AUTOMATION PIPELINE - EXECUTION SUMMARY")
            report.append("="*70)
            report.append(f"\nExecution Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            report.append(f"\n{'='*70}")
            report.append("PROCESSING STATISTICS")
            report.append("="*70)
            report.append(f"\nDocument Ingestion:")
            report.append(f"  Total documents processed: {self.stats['total_documents']}")
            report.append(f"  Successful loads: {self.stats['successful_loads']}")
            report.append(f"  Failed loads: {self.stats['failed_loads']}")
            report.append(f"  Total records extracted: {self.stats['total_records']}")
            
            report.append(f"\nCompliance Validation:")
            report.append(f"  Compliant records: {self.stats['compliant_records']}")
            report.append(f"  Non-compliant records: {self.stats['non_compliant_records']}")
            report.append(f"  Compliance rate: {(self.stats['compliant_records']/max(self.stats['total_records'], 1)*100):.2f}%")
            
            report.append(f"\nAnomaly Detection:")
            report.append(f"  Anomalies detected: {self.stats['anomalies_detected']}")
            report.append(f"  Anomaly rate: {(self.stats['anomalies_detected']/max(self.stats['total_records'], 1)*100):.2f}%")
            
            report.append(f"\n{'='*70}")
            report.append("OUTPUT FILES")
            report.append("="*70)
            report.append(f"\nData Files:")
            report.append(f"  {os.path.join(self.output_dir, 'data', 'raw_data.csv')}")
            report.append(f"  {os.path.join(self.output_dir, 'data', 'processed_data.csv')}")
            report.append(f"  {os.path.join(self.output_dir, 'data', 'validated_data.csv')}")
            report.append(f"  {os.path.join(self.output_dir, 'data', 'final_results.csv')}")
            
            report.append(f"\nReport Files:")
            report.append(f"  {os.path.join(self.output_dir, 'reports', 'compliance_issues.csv')}")
            report.append(f"  {os.path.join(self.output_dir, 'reports', 'anomalies.csv')}")
            
            report.append(f"\n{'='*70}")
            report.append("PIPELINE EXECUTION COMPLETED SUCCESSFULLY")
            report.append("="*70)
            
            # Print report
            report_text = "\n".join(report)
            print(f"\n{report_text}")
            
            # Save report
            report_path = os.path.join(self.output_dir, 'reports', 'pipeline_summary.txt')
            with open(report_path, 'w') as f:
                f.write(report_text)
            
            print(f"\nSummary report saved: {report_path}")
            
            self.log_step("Summary Report Generation", "COMPLETE")
            
        except Exception as e:
            print(f"✗ Error generating summary: {str(e)}")
            self.log_step("Summary Report Generation", "FAILED")
    
    def run_complete_pipeline(self, input_path: str, 
                             is_directory: bool = False) -> Dict[str, any]:
        """
        Execute the complete pipeline
        
        Args:
            input_path (str): Input file or directory path
            is_directory (bool): Whether input is a directory
            
        Returns:
            Dict with pipeline results
        """
        print("\n" + "="*70)
        print("INTEGRATED TAX AUTOMATION PIPELINE")
        print("AI-Driven Data Compliance & Filing System")
        print("="*70)
        
        start_time = datetime.now()
        
        try:
            # Step 1: Ingest
            self.ingest_documents(input_path, is_directory)
            
            # Step 2: Preprocess
            self.preprocess_data()
            
            # Step 3: Classify
            self.classify_documents()
            
            # Step 4: Validate
            self.validate_compliance()
            
            # Step 5: Detect Anomalies
            self.detect_anomalies()
            
            # Step 6: Generate Summary
            self.generate_summary_report()
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            print(f"\n{'='*70}")
            print(f"Pipeline completed in {duration:.2f} seconds")
            print(f"{'='*70}\n")
            
            return {
                'status': 'success',
                'stats': self.stats,
                'duration_seconds': duration,
                'final_data': self.final_results
            }
            
        except Exception as e:
            print(f"\n{'='*70}")
            print(f"Pipeline failed: {str(e)}")
            print(f"{'='*70}\n")
            
            import traceback
            traceback.print_exc()
            
            return {
                'status': 'failed',
                'error': str(e),
                'stats': self.stats
            }


def main():
    """Main execution function"""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python integrated_pipeline.py <input_file_or_directory>")
        print("\nExample:")
        print("  python integrated_pipeline.py data/tax_data.csv")
        print("  python integrated_pipeline.py data/documents/")
        return
    
    input_path = sys.argv[1]
    is_directory = os.path.isdir(input_path)
    
    # Initialize and run pipeline
    pipeline = IntegratedTaxPipeline(output_dir='outputs')
    result = pipeline.run_complete_pipeline(input_path, is_directory)
    
    if result['status'] == 'success':
        print("✓ Pipeline completed successfully!")
        print(f"Check the '{pipeline.output_dir}' directory for all outputs")
    else:
        print(f"✗ Pipeline failed: {result.get('error', 'Unknown error')}")
        sys.exit(1)


if __name__ == "__main__":
    main()
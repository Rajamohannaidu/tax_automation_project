"""
Compliance Validation and Anomaly Detection Module
Validates tax compliance and detects anomalies in financial data
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.ensemble import (
    RandomForestClassifier, IsolationForest,
    GradientBoostingClassifier
)
from sklearn.svm import SVC
from xgboost import XGBClassifier
from sklearn.metrics import (
    classification_report, confusion_matrix,
    accuracy_score, roc_auc_score, roc_curve,
    precision_recall_curve, f1_score
)
from imblearn.over_sampling import SMOTE
from sklearn.preprocessing import StandardScaler
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')


class ComplianceValidator:
    """
    AI-powered compliance validation and anomaly detection system
    """
    
    def __init__(self, data_path=None):
        """
        Initialize compliance validator
        
        Args:
            data_path (str): Path to processed data
        """
        self.data_path = data_path
        self.data = None
        self.models = {}
        self.scaler = StandardScaler()
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.anomaly_detector = None
        
    def load_data(self):
        """Load processed data"""
        if self.data_path:
            self.data = pd.read_csv(self.data_path)
            print(f"Data loaded: {self.data.shape}")
        return self.data
    
    def rule_based_validation(self):
        """
        Apply rule-based compliance checks
        Returns DataFrame with validation results
        """
        print("\nApplying rule-based compliance validation...")
        
        validation_results = pd.DataFrame()
        validation_results['Record_ID'] = self.data['Record_ID']
        
        # Rule 1: Net amount calculation check
        expected_net = (
            self.data['Transaction_Amount'] + 
            self.data['GST_Amount'] - 
            self.data['TDS_Amount']
        )
        validation_results['Net_Amount_Valid'] = (
            np.abs(self.data['Net_Amount'] - expected_net) < 1.0
        )
        
        # Rule 2: GST rate and amount consistency
        expected_gst = self.data['Transaction_Amount'] * (self.data['GST_Rate_%'] / 100)
        validation_results['GST_Consistent'] = (
            np.abs(self.data['GST_Amount'] - expected_gst) < 1.0
        )
        
        # Rule 3: TDS rate and amount consistency
        expected_tds = self.data['Transaction_Amount'] * (self.data['TDS_Rate_%'] / 100)
        validation_results['TDS_Consistent'] = (
            np.abs(self.data['TDS_Amount'] - expected_tds) < 1.0
        )
        
        # Rule 4: Deduction section validation
        validation_results['Deduction_Valid'] = (
            self.data['Deduction_Section'].isin(['80C', '80D', '80G', 'None'])
        )
        
        # Rule 5: Transaction amount range check
        validation_results['Amount_In_Range'] = (
            (self.data['Transaction_Amount'] > 0) & 
            (self.data['Transaction_Amount'] < 1000000)
        )
        
        # Rule 6: Date validity check
        validation_results['Date_Valid'] = (
            pd.to_datetime(self.data['Transaction_Date']) <= pd.Timestamp.now()
        )
        
        # Overall rule-based compliance
        validation_results['Rule_Based_Compliant'] = (
            validation_results['Net_Amount_Valid'] &
            validation_results['GST_Consistent'] &
            validation_results['TDS_Consistent'] &
            validation_results['Deduction_Valid'] &
            validation_results['Amount_In_Range'] &
            validation_results['Date_Valid']
        )
        
        # Add to main data
        self.data = pd.concat([self.data, validation_results], axis=1)
        
        print("\nRule-based Validation Summary:")
        for col in validation_results.columns:
            if col != 'Record_ID':
                compliance_rate = validation_results[col].sum() / len(validation_results) * 100
                print(f"{col}: {compliance_rate:.2f}% compliant")
        
        return validation_results
    
    def prepare_features(self):
        """Prepare features for ML-based compliance prediction"""
        print("\nPreparing features for ML-based compliance validation...")
        
        # Select relevant features
        feature_cols = [
            'Transaction_Amount', 'GST_Rate_%', 'TDS_Rate_%',
            'GST_Amount', 'TDS_Amount', 'Net_Amount',
            'Income_Type_Encoded', 'Expense_Category_Encoded',
            'Deduction_Section_Encoded', 'Year', 'Month', 'Quarter',
            'Tax_Efficiency', 'GST_to_Amount_Ratio', 'TDS_to_Amount_Ratio',
            'Total_Tax_Amount', 'Tax_Burden_Ratio', 'High_Value_Transaction',
            'Zero_GST_Flag', 'Zero_TDS_Flag', 'Net_Amount_Mismatch'
        ]
        
        # Filter available features
        available_features = [col for col in feature_cols if col in self.data.columns]
        
        X = self.data[available_features]
        y = self.data['Compliance_Binary']
        
        # Handle class imbalance with SMOTE
        print(f"\nOriginal class distribution:\n{y.value_counts()}")
        
        smote = SMOTE(random_state=42)
        X_balanced, y_balanced = smote.fit_resample(X, y)
        
        print(f"Balanced class distribution:\n{pd.Series(y_balanced).value_counts()}")
        
        # Split data
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X_balanced, y_balanced, test_size=0.2, random_state=42, stratify=y_balanced
        )
        
        # Scale features
        self.X_train = pd.DataFrame(
            self.scaler.fit_transform(self.X_train),
            columns=X.columns
        )
        self.X_test = pd.DataFrame(
            self.scaler.transform(self.X_test),
            columns=X.columns
        )
        
        print(f"Training set: {self.X_train.shape}")
        print(f"Test set: {self.X_test.shape}")
        
        return self.X_train, self.X_test, self.y_train, self.y_test
    
    def train_compliance_models(self):
        """Train multiple ML models for compliance prediction"""
        print("\n" + "="*60)
        print("TRAINING COMPLIANCE VALIDATION MODELS")
        print("="*60)
        
        # Define models
        models_config = {
            'Random Forest': RandomForestClassifier(
                n_estimators=100, random_state=42, n_jobs=-1
            ),
            'XGBoost': XGBClassifier(
                n_estimators=100, random_state=42, eval_metric='logloss'
            ),
            'Gradient Boosting': GradientBoostingClassifier(
                n_estimators=100, random_state=42
            )
        }
        
        results = {}
        
        for name, model in models_config.items():
            print(f"\nTraining {name}...")
            
            # Train model
            model.fit(self.X_train, self.y_train)
            
            # Make predictions
            y_pred = model.predict(self.X_test)
            y_pred_proba = model.predict_proba(self.X_test)[:, 1]
            
            # Calculate metrics
            accuracy = accuracy_score(self.y_test, y_pred)
            f1 = f1_score(self.y_test, y_pred)
            roc_auc = roc_auc_score(self.y_test, y_pred_proba)
            
            results[name] = {
                'model': model,
                'accuracy': accuracy,
                'f1_score': f1,
                'roc_auc': roc_auc,
                'predictions': y_pred,
                'probabilities': y_pred_proba
            }
            
            print(f"Accuracy: {accuracy:.4f}")
            print(f"F1-Score: {f1:.4f}")
            print(f"ROC-AUC: {roc_auc:.4f}")
            
            self.models[name] = model
        
        self.results = results
        return results
    
    def train_anomaly_detector(self):
        """Train anomaly detection model using Isolation Forest"""
        print("\n" + "="*60)
        print("TRAINING ANOMALY DETECTION MODEL")
        print("="*60)
        
        # Use only numerical features for anomaly detection
        X_anomaly = self.data.select_dtypes(include=[np.number]).drop(
            columns=['Record_ID', 'Compliance_Binary'], errors='ignore'
        )
        
        # Train Isolation Forest
        self.anomaly_detector = IsolationForest(
            contamination=0.1,  # Assume 10% anomalies
            random_state=42,
            n_jobs=-1
        )
        
        # Fit and predict
        anomaly_scores = self.anomaly_detector.fit_predict(X_anomaly)
        self.data['Anomaly_Score'] = anomaly_scores
        self.data['Is_Anomaly'] = (anomaly_scores == -1).astype(int)
        
        print(f"Detected {self.data['Is_Anomaly'].sum()} anomalies")
        print(f"Anomaly rate: {self.data['Is_Anomaly'].mean()*100:.2f}%")
        
        return self.anomaly_detector
    
    def generate_compliance_reports(self):
        """Generate detailed compliance validation reports"""
        print("\n" + "="*60)
        print("DETAILED COMPLIANCE VALIDATION REPORTS")
        print("="*60)
        
        for name, result in self.results.items():
            print(f"\n{name} - Classification Report:")
            print(classification_report(
                self.y_test, result['predictions'],
                target_names=['Non-Compliant', 'Compliant']
            ))
    
    def plot_feature_importance(self, save_path='outputs/feature_importance.png'):
        """Plot feature importance for tree-based models"""
        fig, axes = plt.subplots(1, 3, figsize=(18, 5))
        
        tree_models = ['Random Forest', 'XGBoost', 'Gradient Boosting']
        
        for idx, name in enumerate(tree_models):
            if name in self.models:
                model = self.models[name]
                
                if hasattr(model, 'feature_importances_'):
                    importances = model.feature_importances_
                    feature_names = self.X_train.columns
                    
                    # Sort by importance
                    indices = np.argsort(importances)[::-1][:15]
                    
                    axes[idx].barh(
                        range(len(indices)),
                        importances[indices],
                        color='steelblue'
                    )
                    axes[idx].set_yticks(range(len(indices)))
                    axes[idx].set_yticklabels([feature_names[i] for i in indices])
                    axes[idx].set_xlabel('Importance')
                    axes[idx].set_title(f'{name}\nTop 15 Features')
                    axes[idx].invert_yaxis()
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"\nFeature importance plot saved to: {save_path}")
        plt.close()
    
    def plot_roc_curves(self, save_path='outputs/roc_curves.png'):
        """Plot ROC curves for all models"""
        plt.figure(figsize=(10, 8))
        
        for name, result in self.results.items():
            fpr, tpr, _ = roc_curve(self.y_test, result['probabilities'])
            plt.plot(
                fpr, tpr,
                label=f"{name} (AUC = {result['roc_auc']:.3f})",
                linewidth=2
            )
        
        plt.plot([0, 1], [0, 1], 'k--', linewidth=1, label='Random')
        plt.xlabel('False Positive Rate', fontsize=12)
        plt.ylabel('True Positive Rate', fontsize=12)
        plt.title('ROC Curves - Compliance Prediction', fontsize=14, fontweight='bold')
        plt.legend(loc='lower right', fontsize=10)
        plt.grid(alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"ROC curves saved to: {save_path}")
        plt.close()
    
    def plot_anomaly_analysis(self, save_path='outputs/anomaly_analysis.png'):
        """Visualize anomaly detection results"""
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # Anomaly distribution by compliance
        axes[0, 0].hist(
            [
                self.data[self.data['Is_Anomaly']==0]['Transaction_Amount'],
                self.data[self.data['Is_Anomaly']==1]['Transaction_Amount']
            ],
            label=['Normal', 'Anomaly'],
            bins=30,
            alpha=0.7
        )
        axes[0, 0].set_xlabel('Transaction Amount')
        axes[0, 0].set_ylabel('Frequency')
        axes[0, 0].set_title('Transaction Amount Distribution')
        axes[0, 0].legend()
        
        # Anomaly by compliance status
        anomaly_compliance = pd.crosstab(
            self.data['Is_Anomaly'],
            self.data['Compliance_Flag']
        )
        anomaly_compliance.plot(kind='bar', ax=axes[0, 1], color=['#2ecc71', '#e74c3c'])
        axes[0, 1].set_xlabel('Is Anomaly')
        axes[0, 1].set_ylabel('Count')
        axes[0, 1].set_title('Anomalies by Compliance Status')
        axes[0, 1].set_xticklabels(['Normal', 'Anomaly'], rotation=0)
        axes[0, 1].legend(title='Compliance')
        
        # Tax burden for anomalies
        axes[1, 0].boxplot(
            [
                self.data[self.data['Is_Anomaly']==0]['Tax_Burden_Ratio'].dropna(),
                self.data[self.data['Is_Anomaly']==1]['Tax_Burden_Ratio'].dropna()
            ],
            labels=['Normal', 'Anomaly']
        )
        axes[1, 0].set_ylabel('Tax Burden Ratio')
        axes[1, 0].set_title('Tax Burden Comparison')
        axes[1, 0].grid(axis='y', alpha=0.3)
        
        # Anomaly by income type
        anomaly_income = self.data.groupby('Income_Type')['Is_Anomaly'].sum()
        axes[1, 1].bar(anomaly_income.index, anomaly_income.values, color='coral')
        axes[1, 1].set_xlabel('Income Type')
        axes[1, 1].set_ylabel('Number of Anomalies')
        axes[1, 1].set_title('Anomalies by Income Type')
        axes[1, 1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Anomaly analysis saved to: {save_path}")
        plt.close()
    
    def save_models(self):
        """Save all trained models"""
        # Save best compliance model
        best_model_name = max(self.results.items(), key=lambda x: x[1]['f1_score'])[0]
        best_model = self.models[best_model_name]
        
        joblib.dump({
            'model': best_model,
            'scaler': self.scaler,
            'model_name': best_model_name,
            'feature_names': self.X_train.columns.tolist()
        }, 'models/compliance_validator.pkl')
        
        # Save anomaly detector
        joblib.dump(self.anomaly_detector, 'models/anomaly_detector.pkl')
        
        print(f"\nModels saved successfully")
        print(f"Best compliance model: {best_model_name}")
    
    def generate_compliance_summary(self, save_path='outputs/compliance_summary.csv'):
        """Generate comprehensive compliance summary"""
        summary = self.data[[
            'Record_ID', 'Invoice_Number', 'Transaction_Amount',
            'Compliance_Flag', 'Rule_Based_Compliant', 'Is_Anomaly',
            'Net_Amount_Valid', 'GST_Consistent', 'TDS_Consistent'
        ]].copy()
        
        summary.to_csv(save_path, index=False)
        print(f"\nCompliance summary saved to: {save_path}")
        
        # Also save the complete data with anomaly scores
        self.data.to_csv('data/processed_tax_data.csv', index=False)
        print(f"Updated processed data with anomaly scores saved")
        
        return summary


def main():
    """Main execution function"""
    # Initialize validator
    validator = ComplianceValidator('data/processed_tax_data.csv')
    
    # Load data
    validator.load_data()
    
    # Rule-based validation
    validator.rule_based_validation()
    
    # Prepare features
    validator.prepare_features()
    
    # Train compliance models
    validator.train_compliance_models()
    
    # Train anomaly detector
    validator.train_anomaly_detector()
    
    # Generate reports
    validator.generate_compliance_reports()
    
    # Plot visualizations
    validator.plot_feature_importance()
    validator.plot_roc_curves()
    validator.plot_anomaly_analysis()
    
    # Save models
    validator.save_models()
    
    # Generate summary
    validator.generate_compliance_summary()
    
    print("\n" + "="*60)
    print("COMPLIANCE VALIDATION COMPLETED SUCCESSFULLY")
    print("="*60)
    
    return validator


if __name__ == "__main__":
    validator = main()

"""
Document Classification Module
Classifies financial documents by type (invoice, receipt, credit note, etc.)
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    classification_report, confusion_matrix, 
    accuracy_score, precision_recall_fscore_support
)
from sklearn.preprocessing import StandardScaler
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')


class DocumentClassifier:
    """
    Multi-class document classification system
    """
    
    def __init__(self, data_path=None):
        """
        Initialize the document classifier
        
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
        
    def load_data(self):
        """Load processed data"""
        if self.data_path:
            self.data = pd.read_csv(self.data_path)
            print(f"Data loaded: {self.data.shape}")
        return self.data
    
    def create_document_types(self):
        """
        Create synthetic document type labels based on transaction characteristics
        This simulates different document types based on expense categories
        """
        print("\nCreating document type labels...")
        
        # Map expense categories to document types
        doc_type_mapping = {
            'Office Supplies': 'Invoice',
            'Professional Fees': 'Service_Bill',
            'Rent': 'Rental_Agreement',
            'Utilities': 'Utility_Bill',
            'Travel': 'Travel_Receipt'
        }
        
        self.data['Document_Type'] = self.data['Expense_Category'].map(doc_type_mapping)
        
        print("Document Type Distribution:")
        print(self.data['Document_Type'].value_counts())
        
        return self.data
    
    def prepare_features(self):
        """Prepare features for document classification"""
        print("\nPreparing features for classification...")
        
        # Select relevant features
        feature_cols = [
            'Transaction_Amount', 'GST_Rate_%', 'TDS_Rate_%',
            'GST_Amount', 'TDS_Amount', 'Net_Amount',
            'Income_Type_Encoded', 'Expense_Category_Encoded',
            'Deduction_Section_Encoded', 'Year', 'Month', 'Quarter',
            'Tax_Efficiency', 'GST_to_Amount_Ratio', 'TDS_to_Amount_Ratio',
            'Total_Tax_Amount', 'Tax_Burden_Ratio', 'High_Value_Transaction',
            'Zero_GST_Flag', 'Zero_TDS_Flag'
        ]
        
        # Filter available features
        available_features = [col for col in feature_cols if col in self.data.columns]
        
        X = self.data[available_features]
        y = self.data['Document_Type']
        
        # Split data
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        self.X_train = pd.DataFrame(
            self.scaler.fit_transform(self.X_train),
            columns=self.X_train.columns
        )
        self.X_test = pd.DataFrame(
            self.scaler.transform(self.X_test),
            columns=self.X_test.columns
        )
        
        print(f"Training set: {self.X_train.shape}")
        print(f"Test set: {self.X_test.shape}")
        
        return self.X_train, self.X_test, self.y_train, self.y_test
    
    def train_models(self):
        """Train multiple classification models"""
        print("\n" + "="*60)
        print("TRAINING DOCUMENT CLASSIFICATION MODELS")
        print("="*60)
        
        # Define models
        models_config = {
            'Random Forest': RandomForestClassifier(
                n_estimators=100, random_state=42, n_jobs=-1
            ),
            'Gradient Boosting': GradientBoostingClassifier(
                n_estimators=100, random_state=42
            ),
            'Logistic Regression': LogisticRegression(
                max_iter=1000, random_state=42, n_jobs=-1
            )
        }
        
        results = {}
        
        for name, model in models_config.items():
            print(f"\nTraining {name}...")
            
            # Train model
            model.fit(self.X_train, self.y_train)
            
            # Make predictions
            y_pred = model.predict(self.X_test)
            
            # Calculate metrics
            accuracy = accuracy_score(self.y_test, y_pred)
            precision, recall, f1, _ = precision_recall_fscore_support(
                self.y_test, y_pred, average='weighted'
            )
            
            # Cross-validation score
            cv_scores = cross_val_score(model, self.X_train, self.y_train, cv=5)
            
            results[name] = {
                'model': model,
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'f1_score': f1,
                'cv_mean': cv_scores.mean(),
                'cv_std': cv_scores.std(),
                'predictions': y_pred
            }
            
            print(f"Accuracy: {accuracy:.4f}")
            print(f"Precision: {precision:.4f}")
            print(f"Recall: {recall:.4f}")
            print(f"F1-Score: {f1:.4f}")
            print(f"CV Score: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
            
            self.models[name] = model
        
        self.results = results
        return results
    
    def generate_classification_reports(self):
        """Generate detailed classification reports"""
        print("\n" + "="*60)
        print("DETAILED CLASSIFICATION REPORTS")
        print("="*60)
        
        for name, result in self.results.items():
            print(f"\n{name} - Classification Report:")
            print(classification_report(self.y_test, result['predictions']))
    
    def plot_confusion_matrices(self, save_path='outputs/confusion_matrices.png'):
        """Plot confusion matrices for all models"""
        fig, axes = plt.subplots(1, len(self.models), figsize=(18, 5))
        
        if len(self.models) == 1:
            axes = [axes]
        
        for idx, (name, result) in enumerate(self.results.items()):
            cm = confusion_matrix(self.y_test, result['predictions'])
            
            sns.heatmap(
                cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=sorted(self.y_test.unique()),
                yticklabels=sorted(self.y_test.unique()),
                ax=axes[idx]
            )
            axes[idx].set_title(f'{name}\nAccuracy: {result["accuracy"]:.3f}')
            axes[idx].set_ylabel('True Label')
            axes[idx].set_xlabel('Predicted Label')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"\nConfusion matrices saved to: {save_path}")
        plt.close()
    
    def plot_model_comparison(self, save_path='outputs/model_comparison.png'):
        """Plot comparison of model performances"""
        metrics = ['accuracy', 'precision', 'recall', 'f1_score']
        model_names = list(self.results.keys())
        
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        axes = axes.ravel()
        
        for idx, metric in enumerate(metrics):
            values = [self.results[name][metric] for name in model_names]
            
            axes[idx].bar(model_names, values, color=['#1f77b4', '#ff7f0e', '#2ca02c'])
            axes[idx].set_title(f'{metric.replace("_", " ").title()}', fontsize=12, fontweight='bold')
            axes[idx].set_ylim([0, 1.1])
            axes[idx].set_ylabel('Score')
            axes[idx].grid(axis='y', alpha=0.3)
            
            # Add value labels on bars
            for i, v in enumerate(values):
                axes[idx].text(i, v + 0.02, f'{v:.3f}', ha='center', va='bottom')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Model comparison saved to: {save_path}")
        plt.close()
    
    def save_best_model(self, save_path='models/document_classifier.pkl'):
        """Save the best performing model"""
        # Find best model based on F1 score
        best_model_name = max(self.results.items(), key=lambda x: x[1]['f1_score'])[0]
        best_model = self.models[best_model_name]
        
        # Save model and scaler
        joblib.dump({
            'model': best_model,
            'scaler': self.scaler,
            'model_name': best_model_name,
            'feature_names': self.X_train.columns.tolist()
        }, save_path)
        
        print(f"\nBest model ({best_model_name}) saved to: {save_path}")
        return best_model_name
    
    def predict_document_type(self, features):
        """
        Predict document type for new data
        
        Args:
            features: Feature array or DataFrame
            
        Returns:
            Predicted document type
        """
        best_model_name = max(self.results.items(), key=lambda x: x[1]['f1_score'])[0]
        best_model = self.models[best_model_name]
        
        # Scale features
        features_scaled = self.scaler.transform(features)
        
        # Predict
        prediction = best_model.predict(features_scaled)
        
        return prediction


def main():
    """Main execution function"""
    # Initialize classifier
    classifier = DocumentClassifier('data/processed_tax_data.csv')
    
    # Load data
    classifier.load_data()
    
    # Create document types
    classifier.create_document_types()
    
    # Prepare features
    classifier.prepare_features()
    
    # Train models
    classifier.train_models()
    
    # Generate reports
    classifier.generate_classification_reports()
    
    # Plot visualizations
    classifier.plot_confusion_matrices()
    classifier.plot_model_comparison()
    
    # Save best model
    classifier.save_best_model()
    
    print("\n" + "="*60)
    print("DOCUMENT CLASSIFICATION COMPLETED SUCCESSFULLY")
    print("="*60)
    
    return classifier


if __name__ == "__main__":
    classifier = main()

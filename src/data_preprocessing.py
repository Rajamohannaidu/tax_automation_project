"""
Data Preprocessing Module for Tax Automation
Handles data loading, cleaning, and feature engineering
"""

import pandas as pd
import numpy as np
from datetime import datetime
from sklearn.preprocessing import LabelEncoder, StandardScaler
import warnings
warnings.filterwarnings('ignore')


class TaxDataPreprocessor:
    """
    Comprehensive data preprocessing for tax filing automation
    """
    
    def __init__(self, data_path):
        """
        Initialize the preprocessor with data path
        
        Args:
            data_path (str): Path to the tax data CSV file
        """
        self.data_path = data_path
        self.data = None
        self.label_encoders = {}
        self.scaler = StandardScaler()
        
    def load_data(self):
        """Load the tax data from CSV"""
        print("Loading tax data...")
        self.data = pd.read_csv(self.data_path)
        print(f"Data loaded: {self.data.shape[0]} records, {self.data.shape[1]} columns")
        return self.data
    
    def exploratory_analysis(self):
        """Perform basic exploratory data analysis"""
        print("\n" + "="*60)
        print("EXPLORATORY DATA ANALYSIS")
        print("="*60)
        
        print("\nDataset Shape:", self.data.shape)
        print("\nColumn Names and Types:")
        print(self.data.dtypes)
        
        print("\nMissing Values:")
        print(self.data.isnull().sum())
        
        print("\nBasic Statistics:")
        print(self.data.describe())
        
        print("\nCompliance Flag Distribution:")
        print(self.data['Compliance_Flag'].value_counts())
        
        print("\nIncome Type Distribution:")
        print(self.data['Income_Type'].value_counts())
        
        print("\nExpense Category Distribution:")
        print(self.data['Expense_Category'].value_counts())
        
        return self.data
    
    def clean_data(self):
        """Clean and validate the data"""
        print("\nCleaning data...")
        
        # Convert date column to datetime
        self.data['Transaction_Date'] = pd.to_datetime(self.data['Transaction_Date'])
        
        # Handle missing values
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            self.data[col].fillna(self.data[col].median(), inplace=True)
        
        # Handle categorical missing values
        categorical_cols = self.data.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            self.data[col].fillna(self.data[col].mode()[0], inplace=True)
        
        # Remove duplicates
        initial_shape = self.data.shape[0]
        self.data.drop_duplicates(subset=['Invoice_Number'], keep='first', inplace=True)
        print(f"Removed {initial_shape - self.data.shape[0]} duplicate records")
        
        # Validate numeric ranges
        self.data = self.data[self.data['Transaction_Amount'] >= 0]
        self.data = self.data[self.data['GST_Rate_%'] >= 0]
        self.data = self.data[self.data['TDS_Rate_%'] >= 0]
        
        print("Data cleaning completed")
        return self.data
    
    def feature_engineering(self):
        """Create new features for better model performance"""
        print("\nPerforming feature engineering...")
        
        # Extract date features
        self.data['Year'] = self.data['Transaction_Date'].dt.year
        self.data['Month'] = self.data['Transaction_Date'].dt.month
        self.data['Quarter'] = self.data['Transaction_Date'].dt.quarter
        self.data['Day_of_Week'] = self.data['Transaction_Date'].dt.dayofweek
        self.data['Is_Weekend'] = self.data['Day_of_Week'].isin([5, 6]).astype(int)
        
        # Calculate tax efficiency ratio
        self.data['Tax_Efficiency'] = (
            (self.data['Transaction_Amount'] - self.data['TDS_Amount']) / 
            (self.data['Transaction_Amount'] + 1)
        )
        
        # GST to Transaction ratio
        self.data['GST_to_Amount_Ratio'] = (
            self.data['GST_Amount'] / (self.data['Transaction_Amount'] + 1)
        )
        
        # TDS to Transaction ratio
        self.data['TDS_to_Amount_Ratio'] = (
            self.data['TDS_Amount'] / (self.data['Transaction_Amount'] + 1)
        )
        
        # Total tax burden
        self.data['Total_Tax_Amount'] = self.data['GST_Amount'] + self.data['TDS_Amount']
        self.data['Tax_Burden_Ratio'] = (
            self.data['Total_Tax_Amount'] / (self.data['Transaction_Amount'] + 1)
        )
        
        # Anomaly indicators
        self.data['High_Value_Transaction'] = (
            self.data['Transaction_Amount'] > self.data['Transaction_Amount'].quantile(0.95)
        ).astype(int)
        
        self.data['Zero_GST_Flag'] = (self.data['GST_Amount'] == 0).astype(int)
        self.data['Zero_TDS_Flag'] = (self.data['TDS_Amount'] == 0).astype(int)
        
        # Net amount validation flag
        expected_net = (
            self.data['Transaction_Amount'] + 
            self.data['GST_Amount'] - 
            self.data['TDS_Amount']
        )
        self.data['Net_Amount_Mismatch'] = (
            np.abs(self.data['Net_Amount'] - expected_net) > 1.0
        ).astype(int)
        
        print("Feature engineering completed")
        return self.data
    
    def encode_categorical_features(self):
        """Encode categorical variables"""
        print("\nEncoding categorical features...")
        
        categorical_cols = [
            'Income_Type', 'Expense_Category', 'Deduction_Section'
        ]
        
        for col in categorical_cols:
            if col in self.data.columns:
                le = LabelEncoder()
                self.data[f'{col}_Encoded'] = le.fit_transform(self.data[col].astype(str))
                self.label_encoders[col] = le
        
        # Binary encoding for compliance flag
        self.data['Compliance_Binary'] = (
            self.data['Compliance_Flag'] == 'Compliant'
        ).astype(int)
        
        print("Categorical encoding completed")
        return self.data
    
    def prepare_modeling_data(self, target_col='Compliance_Binary'):
        """
        Prepare data for machine learning models
        
        Args:
            target_col (str): Name of the target column
            
        Returns:
            tuple: X (features), y (target)
        """
        print("\nPreparing data for modeling...")
        
        # Select feature columns (excluding identifiers and target)
        exclude_cols = [
            'Record_ID', 'PAN', 'GSTIN', 'Invoice_Number', 
            'Transaction_Date', 'Compliance_Flag', target_col
        ]
        
        feature_cols = [col for col in self.data.columns if col not in exclude_cols]
        
        X = self.data[feature_cols]
        y = self.data[target_col]
        
        # Handle any remaining non-numeric columns
        X = X.select_dtypes(include=[np.number])
        
        print(f"Features shape: {X.shape}")
        print(f"Target shape: {y.shape}")
        print(f"Target distribution:\n{y.value_counts()}")
        
        return X, y
    
    def get_processed_data(self):
        """Return the fully processed dataset"""
        return self.data
    
    def save_processed_data(self, output_path):
        """Save processed data to CSV"""
        self.data.to_csv(output_path, index=False)
        print(f"\nProcessed data saved to: {output_path}")


def main():
    """Main execution function"""
    # Initialize preprocessor
    preprocessor = TaxDataPreprocessor('data/tax_data.csv')
    
    # Load data
    preprocessor.load_data()
    
    # Exploratory analysis
    preprocessor.exploratory_analysis()
    
    # Clean data
    preprocessor.clean_data()
    
    # Feature engineering
    preprocessor.feature_engineering()
    
    # Encode categorical features
    preprocessor.encode_categorical_features()
    
    # Prepare modeling data
    X, y = preprocessor.prepare_modeling_data()
    
    # Save processed data
    preprocessor.save_processed_data('data/processed_tax_data.csv')
    
    print("\n" + "="*60)
    print("DATA PREPROCESSING COMPLETED SUCCESSFULLY")
    print("="*60)
    
    return preprocessor


if __name__ == "__main__":
    preprocessor = main()

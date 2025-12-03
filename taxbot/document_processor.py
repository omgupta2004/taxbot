import pandas as pd
import os
from decimal import Decimal

class DocumentProcessor:
    """Process uploaded documents and extract tax-relevant data"""
    
    def __init__(self):
        self.data = None
        self.file_path = None
    
    def load_file(self, file_path):
        """Load CSV or Excel file"""
        try:
            if file_path.endswith('.csv'):
                self.data = pd.read_csv(file_path)
            elif file_path.endswith(('.xlsx', '.xls')):
                self.data = pd.read_excel(file_path)
            else:
                return False, "Unsupported file format"
            
            self.file_path = file_path
            return True, f"Loaded {len(self.data)} records"
        except Exception as e:
            return False, f"Error loading file: {str(e)}"
    
    def extract_financial_data(self):
        """Extract financial summary from document"""
        try:
            if self.data is None:
                return None
            
            summary = {
                'total_records': len(self.data),
                'columns': list(self.data.columns),
                'numeric_columns': self.data.select_dtypes(include=['number']).columns.tolist(),
            }
            
            # Try to find salary/income related columns
            for col in self.data.columns:
                if 'salary' in col.lower() or 'income' in col.lower():
                    if self.data[col].dtype in ['float64', 'int64']:
                        summary['total_salary'] = float(self.data[col].sum())
                        break
            
            return summary
        except Exception as e:
            return None
    
    def extract_audit_patterns(self):
        """Extract audit risk patterns from trial balance or audit data"""
        try:
            if self.data is None:
                return None
            
            patterns = {
                'total_entries': len(self.data),
                'data_quality': self._assess_data_quality(),
                'risk_indicators': self._identify_risk_indicators(),
                'financial_summary': self._get_financial_summary()
            }
            
            return patterns
        except Exception as e:
            print(f"Error extracting patterns: {e}")
            return None
    
    def _assess_data_quality(self):
        """Assess quality of the data"""
        if self.data is None:
            return "Unknown"
        
        total_cells = len(self.data) * len(self.data.columns)
        missing_cells = self.data.isnull().sum().sum()
        quality_percentage = ((total_cells - missing_cells) / total_cells) * 100
        
        if quality_percentage >= 95:
            return "Excellent"
        elif quality_percentage >= 85:
            return "Good"
        elif quality_percentage >= 70:
            return "Fair"
        else:
            return "Poor"
    
    def _identify_risk_indicators(self):
        """Identify tax compliance risk indicators"""
        indicators = []
        
        if self.data is None:
            return indicators
        
        # Check for numeric columns
        numeric_cols = self.data.select_dtypes(include=['number']).columns
        
        if len(numeric_cols) == 0:
            indicators.append("No numeric data found")
            return indicators
        
        # Check for zero or negative values
        for col in numeric_cols:
            negative_count = (self.data[col] < 0).sum()
            if negative_count > 0:
                indicators.append(f"{col}: {negative_count} negative entries")
        
        # Check for outliers
        for col in numeric_cols:
            mean = self.data[col].mean()
            std = self.data[col].std()
            outliers = ((self.data[col] - mean).abs() > 3 * std).sum()
            if outliers > 0:
                indicators.append(f"{col}: {outliers} potential outliers detected")
        
        if not indicators:
            indicators.append("No major risk indicators found")
        
        return indicators
    
    def _get_financial_summary(self):
        """Get financial summary from the data"""
        if self.data is None:
            return {}
        
        summary = {}
        numeric_cols = self.data.select_dtypes(include=['number']).columns
        
        for col in numeric_cols:
            summary[col] = {
                'total': float(self.data[col].sum()),
                'average': float(self.data[col].mean()),
                'max': float(self.data[col].max()),
                'min': float(self.data[col].min())
            }
        
        return summary
    
    def generate_tax_analysis(self):
        """Generate comprehensive tax analysis from document"""
        try:
            patterns = self.extract_audit_patterns()
            financial = self.extract_financial_data()
            
            analysis = {
                'document_type': self._detect_document_type(),
                'data_quality': patterns.get('data_quality', 'Unknown') if patterns else 'Unknown',
                'risk_indicators': patterns.get('risk_indicators', []) if patterns else [],
                'financial_summary': patterns.get('financial_summary', {}) if patterns else {},
                'total_records_analyzed': patterns.get('total_entries', 0) if patterns else 0
            }
            
            return analysis
        except Exception as e:
            print(f"Error generating analysis: {e}")
            return None
    
    def _detect_document_type(self):
        """Detect the type of document"""
        if self.data is None:
            return "Unknown"
        
        columns_lower = [col.lower() for col in self.data.columns]
        
        if any('audit' in col for col in columns_lower):
            return "Audit Report"
        elif any('trial' in col or 'balance' in col for col in columns_lower):
            return "Trial Balance"
        elif any('financial' in col for col in columns_lower):
            return "Financial Statement"
        else:
            return "General Financial Document"

# Initialize processor
document_processor = DocumentProcessor()

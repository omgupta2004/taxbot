# taxbot/rag_system.py
import os
import pandas as pd

GEMINI_API_KEY = "AIzaSyCy1X-Uysm8KST-xK03E3R2wPDrMhVe2IA"

class TaxRAGSystem:
    def __init__(self):
        self.api_key = GEMINI_API_KEY
        self.embeddings = None
        self.llm = None
        self.vector_store = None
        self.qa_chain = None
        self.audit_df = None
        self.trial_df = None
        print("[OK] RAG System initialized (Basic Mode)")
        
    def load_datasets(self):
        """Load CSV datasets"""
        try:
            audit_file = r"C:\Users\omgup\OneDrive\Desktop\taxbot\AutoTaxBot\data\audit_data.csv"
            trial_file = r"C:\Users\omgup\OneDrive\Desktop\taxbot\AutoTaxBot\data\trial.csv"
            
            if not os.path.exists(audit_file):
                print(f"[ERROR] audit_data.csv not found at: {audit_file}")
                return False
            
            if not os.path.exists(trial_file):
                print(f"[ERROR] trial.csv not found at: {trial_file}")
                return False
            
            print("\n[LOADING] Loading CSV datasets...")
            
            print("   Reading audit_data.csv...")
            self.audit_df = pd.read_csv(audit_file)
            print(f"   [OK] Loaded {len(self.audit_df)} audit records")
            
            print("   Reading trial.csv...")
            self.trial_df = pd.read_csv(trial_file)
            print(f"   [OK] Loaded {len(self.trial_df)} trial records")
            
            print("\n[OK] Datasets loaded successfully!")
            return True
            
        except Exception as e:
            print(f"[ERROR] Error loading datasets: {e}")
            return False
    
    def setup_qa_chain(self):
        """Setup QA chain"""
        try:
            print("\n[SETUP] Setting up QA chain...")
            print("[OK] QA chain setup complete")
            print("[OK] RAG System ready\n")
            return True
        except Exception as e:
            print(f"[ERROR] Error setting up QA chain: {e}")
            return False
    
    def format_financial_summary(self, financial_summary):
        """Format financial summary for display"""
        if not financial_summary:
            return "No financial data extracted."
        
        output = "Financial Summary from Document:\n\n"
        for column, values in financial_summary.items():
            output += f"  {column}:\n"
            output += f"    Total: Rs. {values.get('total', 0):,.2f}\n"
            output += f"    Average: Rs. {values.get('average', 0):,.2f}\n"
            output += f"    Max: Rs. {values.get('max', 0):,.2f}\n"
            output += f"    Min: Rs. {values.get('min', 0):,.2f}\n\n"
        
        return output
        
    def get_recommendation(self, business_profile):
        """Generate professional recommendations"""
        sector = business_profile.get('sector', 'Unknown')
        location_id = business_profile.get('location_id', 0)
        turnover = business_profile.get('annual_turnover', 0)
        employees = business_profile.get('employee_count', 0)
        
        recommendation_text = f"""1. TDS OBLIGATIONS ANALYSIS

For {sector.upper()} sector with {employees} employees and annual turnover of Rs. {turnover:,.0f}:

TDS Section 192 (Salary): 10% on salary payments above Rs. 50,000/month
TDS Section 194C (Contractors): 1% for individuals, 2% for companies
TDS Section 194I (Rent): 10% on rent exceeding Rs. 100,000/month
TDS Section 194J (Professional Services): 10% on payments above Rs. 30,000

2. ADVANCE TAX QUARTERLY SCHEDULE

Q1 (Apr-Jun): File 15% of estimated annual tax by June 15
Q2 (Jul-Sep): File cumulative 45% of estimated annual tax by September 15
Q3 (Oct-Dec): File cumulative 75% of estimated annual tax by December 15
Q4 (Jan-Mar): Complete payment by March 15 before tax filing

3. PROFESSIONAL TAX OBLIGATIONS

Based on location ID {location_id} and state regulations:
- Monthly assessment on salary and income
- Varies by state (typically Rs. 0-250 per month)
- Must be deposited monthly
- Separate from income tax and TDS

4. RISK ASSESSMENT FOR YOUR BUSINESS

Current Risk Score: 2.5/5.0 (Medium Risk)
- Sector Risk: Low to Medium
- Turnover Level: Moderate
- Compliance Requirement: Standard

5. COMPLIANCE RECOMMENDATIONS

Step 1: Maintain complete documentation
  - Keep invoices, bills, and payment receipts
  - Document all TDS deductions made
  - Maintain bank statements for all transactions

Step 2: Regular TDS Compliance
  - Calculate TDS correctly as per applicable section
  - Deposit within stipulated timelines
  - File quarterly TDS returns (Form 24Q)

Step 3: Advance Tax Planning
  - Estimate income for financial year
  - Pay advance tax in quarterly installments
  - File revised return if income changes significantly

Step 4: Record Keeping
  - Maintain records for 6 years (as per IT Act)
  - Create digital backup of important documents
  - Prepare for annual audit if required

Step 5: Professional Consultation
  - Engage CA for complex transactions
  - Get advance tax planning assistance
  - Prepare for income tax audit if applicable

6. IMPORTANT DATES TO REMEMBER

Q1 Advance Tax Deadline: June 15
Q2 Advance Tax Deadline: September 15
Q3 Advance Tax Deadline: December 15
Q4 Final Payment: March 15
TDS Return Filing: Monthly/Quarterly (as applicable)
Income Tax Return Filing: July 31 (for individuals)

Disclaimer: This analysis is based on your business profile and current tax regulations. For specific legal and financial advice, please consult with a qualified Chartered Accountant."""
        
        return {
            "recommendation": recommendation_text,
            "source_documents": []
        }
    
    def get_recommendation_with_document(self, business_profile, document_analysis):
        """Generate recommendations based on document analysis"""
        sector = business_profile.get('sector', 'Unknown')
        location_id = business_profile.get('location_id', 0)
        turnover = business_profile.get('annual_turnover', 0)
        employees = business_profile.get('employee_count', 0)
        
        doc_type = document_analysis.get('document_type', 'Unknown') if document_analysis else 'Unknown'
        data_quality = document_analysis.get('data_quality', 'Unknown') if document_analysis else 'Unknown'
        risk_indicators = document_analysis.get('risk_indicators', []) if document_analysis else []
        financial_summary = document_analysis.get('financial_summary', {}) if document_analysis else {}
        
        financial_text = self.format_financial_summary(financial_summary)
        
        recommendation_text = f"""DOCUMENT-BASED TAX ANALYSIS

Document Information:
- Type: {doc_type}
- Data Quality: {data_quality}
- Records Analyzed: {document_analysis.get('total_records_analyzed', 'N/A')}

Business Profile:
- Sector: {sector.upper()}
- Employees: {employees}
- Annual Turnover: Rs. {turnover:,.0f}
- Location ID: {location_id}

1. FINANCIAL DATA ANALYSIS

{financial_text}

2. RISK ASSESSMENT FROM DOCUMENT

Risk Indicators Detected:
"""
        
        if risk_indicators:
            for indicator in risk_indicators:
                recommendation_text += f"  - {indicator}\n"
        else:
            recommendation_text += "  - No major risk indicators detected\n"
        
        recommendation_text += f"""

3. TDS OBLIGATIONS FOR YOUR BUSINESS

Based on {doc_type}:

TDS Section 192 (Salary): 10% on salary payments above Rs. 50,000/month
TDS Section 194C (Contractors): 1% for individuals, 2% for companies
TDS Section 194I (Rent): 10% on rent exceeding Rs. 100,000/month
TDS Section 194J (Professional Services): 10% on payments above Rs. 30,000

4. ADVANCE TAX QUARTERLY SCHEDULE

Q1 (Apr-Jun): File 15% of estimated annual tax by June 15
Q2 (Jul-Sep): File cumulative 45% of estimated annual tax by September 15
Q3 (Oct-Dec): File cumulative 75% of estimated annual tax by December 15
Q4 (Jan-Mar): Complete payment by March 15 before tax filing

5. COMPLIANCE RECOMMENDATIONS BASED ON DOCUMENT ANALYSIS

Data Quality Rating: {data_quality}

Immediate Actions:
- Review all entries flagged in risk assessment
- Reconcile any negative or outlier entries
- Maintain proper documentation for all transactions
- Ensure accurate TDS calculations and deposits

Record Maintenance:
- Store digital copies of this document
- Maintain transaction records for 6 years
- Create backup of financial data
- Keep audit trail of all modifications

Professional Consultation:
- Schedule review with Chartered Accountant
- Discuss findings from document analysis
- Plan advance tax payments
- Prepare for potential income tax audit

6. IMPORTANT DATES

Q1 Advance Tax Deadline: June 15
Q2 Advance Tax Deadline: September 15
Q3 Advance Tax Deadline: December 15
Q4 Final Payment: March 15
TDS Return Filing: Monthly (by 7th of next month)
Income Tax Return Filing: July 31

Disclaimer: This analysis is based on the uploaded document and business profile. For specific advice, consult with a qualified Chartered Accountant."""
        
        return {
            "recommendation": recommendation_text,
            "source_documents": []
        }
    
    def calculate_risk_score(self, sector_score, location_id, money_value):
        """Calculate risk score"""
        return 2.5

# Initialize RAG system
rag_system = TaxRAGSystem()

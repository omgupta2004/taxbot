from decimal import Decimal

class TaxCalculator:
    """Calculate various tax components for Indian businesses"""
    
    # TDS Rates (as per Indian Income Tax Act)
    TDS_RATES = {
        'salary': 0.10,  # Section 192 - varies by slab, using average
        'contractor': 0.01,  # Section 194C - 1% for individuals, 2% for companies
        'rent': 0.10,  # Section 194I - 10% for rent
        'professional': 0.10,  # Section 194J - 10% for professional services
    }
    
    # Professional Tax rates by state (sample - Maharashtra)
    PT_SLABS = [
        (0, 7500, 0),
        (7501, 10000, 175),
        (10001, float('inf'), 200),
    ]
    
    def calculate_tds_salary(self, annual_salary, employee_count):
        """Calculate TDS on salary (Section 192)"""
        total_salary = Decimal(str(annual_salary))
        rate = Decimal(str(self.TDS_RATES['salary']))
        return round(total_salary * rate, 2)
    
    def calculate_tds_contractor(self, contractor_payments):
        """Calculate TDS on contractor payments (Section 194C)"""
        payments = Decimal(str(contractor_payments))
        rate = Decimal(str(self.TDS_RATES['contractor']))
        return round(payments * rate, 2)
    
    def calculate_tds_rent(self, rent_payments):
        """Calculate TDS on rent (Section 194I)"""
        rent = Decimal(str(rent_payments))
        rate = Decimal(str(self.TDS_RATES['rent']))
        return round(rent * rate, 2)
    
    def calculate_tds_professional(self, professional_payments):
        """Calculate TDS on professional services (Section 194J)"""
        payments = Decimal(str(professional_payments))
        rate = Decimal(str(self.TDS_RATES['professional']))
        return round(payments * rate, 2)
    
    def calculate_advance_tax(self, estimated_income, quarter):
        """Calculate advance tax for given quarter"""
        income = Decimal(str(estimated_income))
        
        # Advance tax percentages per quarter
        quarter_percentages = {
            'Q1': Decimal('0.15'),  # 15% by June 15
            'Q2': Decimal('0.45'),  # 45% by Sept 15 
            'Q3': Decimal('0.75'),  # 75% by Dec 15 
            'Q4': Decimal('1.00'),  # 100% by March 15 
        }
        
        # Simplified tax calculation (assuming 30% corporate tax rate)
        total_tax = income * Decimal('0.30')
        advance_tax = total_tax * quarter_percentages.get(quarter, Decimal('0.15'))
        
        return round(advance_tax, 2)
    
    def calculate_professional_tax(self, monthly_salary, employee_count):
        """Calculate professional tax based on salary slabs"""
        monthly = float(monthly_salary)
        pt_per_employee = 0
        
        for min_sal, max_sal, pt_amount in self.PT_SLABS:
            if min_sal <= monthly <= max_sal:
                pt_per_employee = pt_amount
                break
        
        total_pt = pt_per_employee * employee_count * 12  
        return Decimal(str(total_pt))
    
    def calculate_risk_adjusted_tax(self, base_tax, risk_score):
        """Adjust tax estimates based on risk score"""
        tax = Decimal(str(base_tax))
        risk = Decimal(str(risk_score))
        
        
        adjustment_factor = Decimal('1.0') + (risk * Decimal('0.1'))
        adjusted_tax = tax * adjustment_factor
        
        return round(adjusted_tax, 2)

# taxbot/models.py
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class BusinessProfile(models.Model):
    SECTOR_CHOICES = [
        ('manufacturing', 'Manufacturing'),
        ('services', 'Services'),
        ('trading', 'Trading'),
        ('it', 'IT/Software'),
        ('construction', 'Construction'),
        ('other', 'Other'),
    ]
    
    business_name = models.CharField(max_length=200)
    pan_number = models.CharField(max_length=10, unique=True)
    sector = models.CharField(max_length=50, choices=SECTOR_CHOICES)
    location_id = models.IntegerField()
    district = models.CharField(max_length=100)
    annual_turnover = models.DecimalField(max_digits=15, decimal_places=2)
    employee_count = models.IntegerField(validators=[MinValueValidator(1)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.business_name} - {self.pan_number}"
    
    class Meta:
        ordering = ['-created_at']


class TaxCalculation(models.Model):
    QUARTER_CHOICES = [
        ('Q1', 'Q1 (Apr-Jun)'),
        ('Q2', 'Q2 (Jul-Sep)'),
        ('Q3', 'Q3 (Oct-Dec)'),
        ('Q4', 'Q4 (Jan-Mar)'),
    ]
    
    profile = models.ForeignKey(BusinessProfile, on_delete=models.CASCADE, related_name='tax_calculations')
    financial_year = models.CharField(max_length=10)
    quarter = models.CharField(max_length=2, choices=QUARTER_CHOICES)
    
    # TDS Components
    tds_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tds_contractor = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tds_rent = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tds_professional = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_tds = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Advance Tax
    advance_tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Professional Tax
    professional_tax = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Risk Assessment
    risk_score = models.FloatField(default=0)
    audit_risk = models.FloatField(default=0)
    
    calculated_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.profile.business_name} - {self.financial_year} {self.quarter}"
    
    class Meta:
        ordering = ['-calculated_at']


class Document(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    profile = models.ForeignKey(BusinessProfile, on_delete=models.CASCADE, related_name='documents')
    document_file = models.FileField(upload_to='documents/')
    document_type = models.CharField(max_length=50)
    upload_date = models.DateTimeField(auto_now_add=True)
    processed_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    def __str__(self):
        return f"{self.profile.business_name} - {self.document_type}"
    
    class Meta:
        ordering = ['-upload_date']


class Recommendation(models.Model):
    profile = models.ForeignKey(BusinessProfile, on_delete=models.CASCADE, related_name='recommendations')
    recommendation_text = models.TextField()
    risk_level = models.CharField(max_length=20)
    confidence_score = models.FloatField()
    generated_date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Recommendation for {self.profile.business_name}"
    
    class Meta:
        ordering = ['-generated_date']

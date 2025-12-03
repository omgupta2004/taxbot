# taxbot/admin.py
from django.contrib import admin
from .models import BusinessProfile, TaxCalculation, Document, Recommendation

@admin.register(BusinessProfile)
class BusinessProfileAdmin(admin.ModelAdmin):
    list_display = ['business_name', 'pan_number', 'sector', 'location_id', 'created_at']
    search_fields = ['business_name', 'pan_number']
    list_filter = ['sector', 'created_at']

@admin.register(TaxCalculation)
class TaxCalculationAdmin(admin.ModelAdmin):
    list_display = ['profile', 'financial_year', 'quarter', 'total_tds', 'advance_tax_amount', 'calculated_at']
    list_filter = ['financial_year', 'quarter']

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['profile', 'document_type', 'processed_status', 'upload_date']
    list_filter = ['processed_status', 'document_type']

@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ['profile', 'risk_level', 'confidence_score', 'generated_date']
    list_filter = ['risk_level', 'generated_date']

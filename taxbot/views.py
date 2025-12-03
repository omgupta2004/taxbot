# taxbot/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import FileResponse
from .models import BusinessProfile, TaxCalculation, Document, Recommendation
from .tax_calculator import TaxCalculator
from .document_processor import document_processor
from .rag_system import rag_system

calculator = TaxCalculator()

def home(request):
    """Home page - Dashboard"""
    profiles = BusinessProfile.objects.all()[:10]
    recent_calculations = TaxCalculation.objects.all()[:5]
    context = {
        'profiles': profiles,
        'total_profiles': BusinessProfile.objects.count(),
        'recent_calculations': recent_calculations,
    }
    return render(request, 'home.html', context)

def about(request):
    """About page"""
    return render(request, 'about.html')

def create_profile(request):
    """Create a new business profile"""
    if request.method == 'POST':
        try:
            profile = BusinessProfile.objects.create(
                business_name=request.POST.get('business_name'),
                pan_number=request.POST.get('pan_number'),
                sector=request.POST.get('sector'),
                location_id=int(request.POST.get('location_id')),
                district=request.POST.get('district'),
                annual_turnover=request.POST.get('annual_turnover'),
                employee_count=int(request.POST.get('employee_count')),
            )
            messages.success(request, 'Business profile created successfully!')
            return redirect('profile_detail', profile.id)
        except ValueError:
            messages.error(request, 'Please enter valid numbers for Location ID, Turnover, and Employees')
        except Exception as e:
            messages.error(request, f'Error creating profile: {str(e)}')
    
    return render(request, 'create_profile.html')

def profile_detail(request, profile_id):
    """View profile details"""
    profile = get_object_or_404(BusinessProfile, id=profile_id)
    documents = profile.documents.all()
    calculations = profile.tax_calculations.all()
    
    context = {
        'profile': profile,
        'documents': documents,
        'calculations': calculations,
    }
    return render(request, 'profile_detail.html', context)

def calculate_taxes(request, profile_id):
    """Calculate taxes for a business profile"""
    profile = get_object_or_404(BusinessProfile, id=profile_id)
    
    if request.method == 'POST':
        try:
            # Get input values from form
            salary_payments = float(request.POST.get('salary_payments', 0))
            contractor_payments = float(request.POST.get('contractor_payments', 0))
            rent_payments = float(request.POST.get('rent_payments', 0))
            professional_payments = float(request.POST.get('professional_payments', 0))
            
            # Calculate TDS for each category
            tds_salary = calculator.calculate_tds_salary(salary_payments, profile.employee_count)
            tds_contractor = calculator.calculate_tds_contractor(contractor_payments)
            tds_rent = calculator.calculate_tds_rent(rent_payments)
            tds_professional = calculator.calculate_tds_professional(professional_payments)
            
            # Calculate total TDS
            total_tds = tds_salary + tds_contractor + tds_rent + tds_professional
            
            # Calculate advance tax
            advance_tax = calculator.calculate_advance_tax(
                profile.annual_turnover,
                request.POST.get('quarter', 'Q1')
            )
            
            # Calculate professional tax
            professional_tax = calculator.calculate_professional_tax(
                profile.annual_turnover / 12 / profile.employee_count,
                profile.employee_count
            )
            
            # Calculate risk score
            risk_score = 2.5
            audit_risk = risk_score * 0.8
            
            # Create tax calculation record
            calculation = TaxCalculation.objects.create(
                profile=profile,
                financial_year=request.POST.get('financial_year', '2024-25'),
                quarter=request.POST.get('quarter', 'Q1'),
                tds_salary=tds_salary,
                tds_contractor=tds_contractor,
                tds_rent=tds_rent,
                tds_professional=tds_professional,
                total_tds=total_tds,
                advance_tax_amount=advance_tax,
                professional_tax=professional_tax,
                risk_score=risk_score,
                audit_risk=audit_risk
            )
            
            messages.success(request, 'Tax calculation completed successfully!')
            return redirect('calculation_result', calculation.id)
            
        except ValueError:
            messages.error(request, 'Please enter valid numbers for all fields')
        except Exception as e:
            messages.error(request, f'Error calculating taxes: {str(e)}')
    
    return render(request, 'calculate_taxes.html', {'profile': profile})

def calculation_result(request, calculation_id):
    """View tax calculation results"""
    calculation = get_object_or_404(TaxCalculation, id=calculation_id)
    context = {
        'calculation': calculation,
        'profile': calculation.profile
    }
    return render(request, 'calculation_result.html', context)

def get_recommendations(request, profile_id):
    """Get AI recommendations for a business profile"""
    profile = get_object_or_404(BusinessProfile, id=profile_id)
    
    business_data = {
        'sector': profile.sector,
        'location_id': profile.location_id,
        'annual_turnover': float(profile.annual_turnover),
        'employee_count': profile.employee_count
    }
    
    result = rag_system.get_recommendation(business_data)
    
    recommendation, created = Recommendation.objects.get_or_create(
        profile=profile,
        defaults={
            'recommendation_text': result['recommendation'],
            'risk_level': 'Medium',
            'confidence_score': 0.85
        }
    )
    
    if not created:
        recommendation.recommendation_text = result['recommendation']
        recommendation.risk_level = 'Medium'
        recommendation.confidence_score = 0.85
        recommendation.save()
    
    context = {
        'profile': profile,
        'recommendation': recommendation
    }
    
    return render(request, 'recommendation_detail.html', context)

def upload_document(request, profile_id):
    """Upload and process document for a profile"""
    profile = get_object_or_404(BusinessProfile, id=profile_id)
    
    if request.method == 'POST' and request.FILES.get('document'):
        try:
            uploaded_file = request.FILES['document']
            
            # Save the file
            document = Document.objects.create(
                profile=profile,
                document_file=uploaded_file,
                document_type=request.POST.get('document_type', 'Other'),
                processed_status='processing'
            )
            
            # Process the document
            file_path = document.document_file.path
            
            # Load and analyze the document
            success, message = document_processor.load_file(file_path)
            
            if success:
                # Generate analysis
                analysis = document_processor.generate_tax_analysis()
                
                # Update document status
                document.processed_status = 'completed'
                document.save()
                
                # Generate enhanced recommendations based on document
                business_data = {
                    'sector': profile.sector,
                    'location_id': profile.location_id,
                    'annual_turnover': float(profile.annual_turnover),
                    'employee_count': profile.employee_count,
                    'document_analysis': analysis
                }
                
                result = rag_system.get_recommendation_with_document(business_data, analysis)
                
                # Create recommendation
                recommendation, created = Recommendation.objects.get_or_create(
                    profile=profile,
                    defaults={
                        'recommendation_text': result['recommendation'],
                        'risk_level': analysis.get('data_quality', 'Medium'),
                        'confidence_score': 0.90
                    }
                )
                
                if not created:
                    recommendation.recommendation_text = result['recommendation']
                    recommendation.risk_level = analysis.get('data_quality', 'Medium')
                    recommendation.confidence_score = 0.90
                    recommendation.save()
                
                messages.success(request, 'Document processed successfully! Check AI Recommendations for analysis.')
                return redirect('profile_detail', profile.id)
            else:
                document.processed_status = 'failed'
                document.save()
                messages.error(request, f'Error processing document: {message}')
        except Exception as e:
            messages.error(request, f'Error uploading document: {str(e)}')
    
    return render(request, 'upload_document.html', {'profile': profile})

def download_document(request, document_id):
    """Download uploaded document"""
    document = get_object_or_404(Document, id=document_id)
    
    try:
        file_path = document.document_file.path
        response = FileResponse(open(file_path, 'rb'))
        response['Content-Disposition'] = f'attachment; filename="{document.document_file.name}"'
        return response
    except Exception as e:
        messages.error(request, f'Error downloading file: {str(e)}')
        return redirect('profile_detail', document.profile.id)

def document_analysis(request, document_id):
    """View detailed analysis of a document"""
    document = get_object_or_404(Document, id=document_id)
    profile = document.profile
    
    # Get the analysis
    analysis = None
    if document.document_file:
        file_path = document.document_file.path
        success, message = document_processor.load_file(file_path)
        
        if success:
            analysis = document_processor.generate_tax_analysis()
    
    context = {
        'document': document,
        'profile': profile,
        'analysis': analysis
    }
    
    return render(request, 'document_analysis.html', context)

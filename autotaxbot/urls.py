# autotaxbot/urls.py
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from taxbot import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('create-profile/', views.create_profile, name='create_profile'),
    path('profile/<int:profile_id>/', views.profile_detail, name='profile_detail'),
    path('profile/<int:profile_id>/calculate/', views.calculate_taxes, name='calculate_taxes'),
    path('calculation/<int:calculation_id>/result/', views.calculation_result, name='calculation_result'),
    path('profile/<int:profile_id>/recommendations/', views.get_recommendations, name='get_recommendations'),
    path('profile/<int:profile_id>/upload/', views.upload_document, name='upload_document'),
    path('about/', views.about, name='about'),
    path('profile/<int:profile_id>/recommendations/', views.get_recommendations, name='get_recommendations'),
    path('profile/<int:profile_id>/upload-document/', views.upload_document, name='upload_document'),
    path('document/<int:document_id>/download/', views.download_document, name='download_document'),
    path('document/<int:document_id>/analysis/', views.document_analysis, name='document_analysis'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

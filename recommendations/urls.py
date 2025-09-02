from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path('dashboard/', views.recommendation_dashboard, name='recommendation_dashboard'),
    
    # API endpoints
    path('api/recommendations/', views.api_recommendations, name='api_recommendations'),
    path('api/record-behavior/', views.api_record_behavior, name='api_record_behavior'),
    path('api/user-behaviors/', views.api_user_behaviors, name='api_user_behaviors'),
    path('api/similar-products/<int:product_id>/', views.api_similar_products, name='api_similar_products'),
    path('api/stats/', views.api_recommendation_stats, name='api_recommendation_stats'),
    path('api/update-recommendations/', views.api_update_recommendations, name='api_update_recommendations'),
    path('api/model-status/', views.api_model_status, name='api_model_status'),
] 
from django.contrib import admin
from .models import UserBehavior, ProductSimilarity, UserRecommendation, ProductEmbedding, RecommendationModel

@admin.register(UserBehavior)
class UserBehaviorAdmin(admin.ModelAdmin):
    list_display = ['user', 'product', 'behavior_type', 'rating', 'timestamp']
    list_filter = ['behavior_type', 'timestamp']
    search_fields = ['user__username', 'product__name']
    ordering = ['-timestamp']
    readonly_fields = ['timestamp']

@admin.register(ProductSimilarity)
class ProductSimilarityAdmin(admin.ModelAdmin):
    list_display = ['product1', 'product2', 'similarity_score', 'created_at']
    list_filter = ['created_at']
    search_fields = ['product1__name', 'product2__name']
    ordering = ['-similarity_score']
    readonly_fields = ['created_at']

@admin.register(UserRecommendation)
class UserRecommendationAdmin(admin.ModelAdmin):
    list_display = ['user', 'product', 'score', 'algorithm', 'created_at']
    list_filter = ['algorithm', 'created_at']
    search_fields = ['user__username', 'product__name']
    ordering = ['-score']
    readonly_fields = ['created_at']

@admin.register(ProductEmbedding)
class ProductEmbeddingAdmin(admin.ModelAdmin):
    list_display = ['product', 'created_at', 'updated_at']
    list_filter = ['created_at', 'updated_at']
    search_fields = ['product__name']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(RecommendationModel)
class RecommendationModelAdmin(admin.ModelAdmin):
    list_display = ['name', 'model_type', 'is_active', 'accuracy', 'created_at']
    list_filter = ['model_type', 'is_active', 'created_at']
    search_fields = ['name']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']

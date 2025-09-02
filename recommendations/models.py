from django.db import models
from django.contrib.auth.models import User
from store.models import Product
import json

class UserBehavior(models.Model):
    BEHAVIOR_TYPES = [
        ('view', 'Product View'),
        ('add_to_cart', 'Add to Cart'),
        ('purchase', 'Purchase'),
        ('like', 'Like'),
        ('dislike', 'Dislike'),
        ('review', 'Review'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='behaviors')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='user_behaviors')
    behavior_type = models.CharField(max_length=20, choices=BEHAVIOR_TYPES)
    rating = models.FloatField(null=True, blank=True)  # For review behaviors
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'product', 'behavior_type', 'timestamp']
    
    def __str__(self):
        return f"{self.user.username} {self.behavior_type} {self.product.name}"

class ProductSimilarity(models.Model):
    product1 = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='similarities_as_product1')
    product2 = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='similarities_as_product2')
    similarity_score = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['product1', 'product2']
    
    def __str__(self):
        return f"{self.product1.name} - {self.product2.name}: {self.similarity_score:.3f}"

class UserRecommendation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recommendations')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='user_recommendations')
    score = models.FloatField()
    algorithm = models.CharField(max_length=50)  # e.g., 'collaborative_filtering', 'content_based'
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'product', 'algorithm']
    
    def __str__(self):
        return f"{self.user.username} - {self.product.name}: {self.score:.3f}"

class ProductEmbedding(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='embedding')
    embedding_vector = models.TextField()  # JSON string of embedding
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Embedding for {self.product.name}"
    
    def get_embedding(self):
        """Return the embedding as a list of floats"""
        return json.loads(self.embedding_vector)
    
    def set_embedding(self, embedding_list):
        """Set the embedding from a list of floats"""
        self.embedding_vector = json.dumps(embedding_list)
        self.save()

class RecommendationModel(models.Model):
    MODEL_TYPES = [
        ('collaborative_filtering', 'Collaborative Filtering'),
        ('content_based', 'Content Based'),
        ('hybrid', 'Hybrid'),
    ]
    
    name = models.CharField(max_length=100)
    model_type = models.CharField(max_length=30, choices=MODEL_TYPES)
    model_file = models.FileField(upload_to='models/', blank=True, null=True)
    parameters = models.TextField(blank=True)  # JSON string of model parameters
    accuracy = models.FloatField(null=True, blank=True)
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} ({self.model_type})"
    
    def get_parameters(self):
        """Return the parameters as a dictionary"""
        if self.parameters:
            return json.loads(self.parameters)
        return {}
    
    def set_parameters(self, params_dict):
        """Set the parameters from a dictionary"""
        self.parameters = json.dumps(params_dict)
        self.save()

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import StandardScaler
from django.contrib.auth.models import User
from django.db.models import Avg, Count
from store.models import Product, Review
from .models import UserBehavior, ProductSimilarity, UserRecommendation, ProductEmbedding
import json
import pickle
from datetime import datetime, timedelta

# Import Cython optimizations
try:
    from .cython_optimizations import (
        cosine_similarity_cython,
        calculate_user_similarity_matrix_cython,
        calculate_product_similarity_matrix_cython,
        weighted_average_cython,
        normalize_ratings_cython
    )
    CYTHON_AVAILABLE = True
except ImportError:
    # Fallback to pure Python if Cython is not compiled
    CYTHON_AVAILABLE = False
    print("Warning: Cython optimizations not available. Using pure Python implementations.")

class RecommendationEngine:
    def __init__(self):
        self.user_similarity_matrix = None
        self.product_similarity_matrix = None
        self.user_item_matrix = None
        self.product_features = None
        self.scaler = StandardScaler()
        self.tfidf_vectorizer = TfidfVectorizer(max_features=100, stop_words='english')
        
    def build_user_item_matrix(self):
        """Build user-item interaction matrix"""
        # Get all user behaviors
        behaviors = UserBehavior.objects.select_related('user', 'product').all()
        
        # Create DataFrame
        data = []
        for behavior in behaviors:
            # Weight different behaviors
            weight = self._get_behavior_weight(behavior.behavior_type)
            if behavior.rating:
                weight *= behavior.rating / 5.0  # Normalize rating
            
            data.append({
                'user_id': behavior.user.id,
                'product_id': behavior.product.id,
                'weight': weight
            })
        
        if not data:
            return None
            
        df = pd.DataFrame(data)
        
        # Create pivot table
        self.user_item_matrix = df.pivot_table(
            index='user_id', 
            columns='product_id', 
            values='weight', 
            aggfunc='sum', 
            fill_value=0
        )
        
        return self.user_item_matrix
    
    def _get_behavior_weight(self, behavior_type):
        """Get weight for different behavior types"""
        weights = {
            'view': 1.0,
            'add_to_cart': 3.0,
            'purchase': 5.0,
            'like': 2.0,
            'dislike': -1.0,
            'review': 4.0,
        }
        return weights.get(behavior_type, 1.0)
    
    def build_product_features(self):
        """Build product feature matrix"""
        products = Product.objects.prefetch_related('category').all()
        
        # Extract features
        features = []
        for product in products:
            # Basic features
            feature_vector = [
                float(product.price),
                float(product.rating),
                float(product.num_reviews),
                product.category.id if product.category else 0,
            ]
            
            # Text features (description)
            text_features = self._extract_text_features(product.description)
            feature_vector.extend(text_features)
            
            features.append(feature_vector)
        
        if features:
            self.product_features = np.array(features)
            # Normalize features
            self.product_features = self.scaler.fit_transform(self.product_features)
        
        return self.product_features
    
    def _extract_text_features(self, text):
        """Extract text features using TF-IDF"""
        try:
            # Simple feature extraction - word count, average word length
            words = text.split()
            return [
                len(words),
                np.mean([len(word) for word in words]) if words else 0,
                len(set(words)),  # unique words
            ]
        except:
            return [0, 0, 0]
    
    def calculate_user_similarities(self):
        """Calculate user similarity matrix using Cython optimization"""
        if self.user_item_matrix is None:
            self.build_user_item_matrix()
        
        if self.user_item_matrix is None:
            return None
        
        matrix = self.user_item_matrix.values
        
        if CYTHON_AVAILABLE:
            self.user_similarity_matrix = calculate_user_similarity_matrix_cython(matrix)
        else:
            # Fallback to scikit-learn
            self.user_similarity_matrix = cosine_similarity(matrix)
        
        return self.user_similarity_matrix
    
    def calculate_product_similarities(self):
        """Calculate product similarity matrix using Cython optimization"""
        if self.product_features is None:
            self.build_product_features()
        
        if self.product_features is None:
            return None
        
        if CYTHON_AVAILABLE:
            self.product_similarity_matrix = calculate_product_similarity_matrix_cython(self.product_features)
        else:
            # Fallback to scikit-learn
            self.product_similarity_matrix = cosine_similarity(self.product_features)
        
        return self.product_similarity_matrix
    
    def collaborative_filtering_recommendations(self, user_id, n_recommendations=10):
        """Generate collaborative filtering recommendations"""
        if self.user_similarity_matrix is None:
            self.calculate_user_similarities()
        
        if self.user_similarity_matrix is None:
            return []
        
        # Find user index
        user_ids = self.user_item_matrix.index.tolist()
        if user_id not in user_ids:
            return []
        
        user_idx = user_ids.index(user_id)
        
        # Get similar users
        user_similarities = self.user_similarity_matrix[user_idx]
        similar_users = np.argsort(user_similarities)[::-1][1:11]  # Top 10 similar users
        
        # Get products rated by similar users
        recommendations = {}
        user_ratings = self.user_item_matrix.iloc[user_idx]
        
        for similar_user_idx in similar_users:
            similarity = user_similarities[similar_user_idx]
            similar_user_ratings = self.user_item_matrix.iloc[similar_user_idx]
            
            for product_id, rating in similar_user_ratings.items():
                if rating > 0 and user_ratings[product_id] == 0:  # User hasn't rated this product
                    if product_id not in recommendations:
                        recommendations[product_id] = []
                    recommendations[product_id].append(rating * similarity)
        
        # Calculate weighted average scores
        final_recommendations = []
        for product_id, scores in recommendations.items():
            if CYTHON_AVAILABLE:
                avg_score = weighted_average_cython(
                    np.array(scores), 
                    np.ones(len(scores))
                )
            else:
                avg_score = np.mean(scores)
            
            final_recommendations.append((product_id, avg_score))
        
        # Sort by score and return top recommendations
        final_recommendations.sort(key=lambda x: x[1], reverse=True)
        return final_recommendations[:n_recommendations]
    
    def content_based_recommendations(self, user_id, n_recommendations=10):
        """Generate content-based recommendations"""
        if self.product_similarity_matrix is None:
            self.calculate_product_similarities()
        
        if self.product_similarity_matrix is None:
            return []
        
        # Get user's rated products (including views and cart additions)
        user_behaviors = UserBehavior.objects.filter(
            user_id=user_id,
            behavior_type__in=['purchase', 'like', 'review', 'view', 'add_to_cart']
        ).values_list('product_id', flat=True)
        
        if not user_behaviors:
            return []
        
        # Get product indices
        product_ids = list(self.user_item_matrix.columns)
        user_product_indices = [product_ids.index(pid) for pid in user_behaviors if pid in product_ids]
        
        if not user_product_indices:
            return []
        
        # Calculate average product profile
        user_profile = np.mean(self.product_features[user_product_indices], axis=0)
        
        # Calculate similarity with all products
        similarities = []
        for i, product_features in enumerate(self.product_features):
            if i < len(product_ids) and product_ids[i] not in user_behaviors:  # Don't recommend already rated products
                if CYTHON_AVAILABLE:
                    similarity = cosine_similarity_cython(user_profile, product_features)
                else:
                    similarity = np.dot(user_profile, product_features) / (
                        np.linalg.norm(user_profile) * np.linalg.norm(product_features)
                    )
                similarities.append((product_ids[i], similarity))
        
        # Sort by similarity and return top recommendations
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:n_recommendations]
    
    def hybrid_recommendations(self, user_id, n_recommendations=10, cf_weight=0.6):
        """Generate hybrid recommendations combining CF and CB"""
        cf_recs = self.collaborative_filtering_recommendations(user_id, n_recommendations * 2)
        cb_recs = self.content_based_recommendations(user_id, n_recommendations * 2)
        
        # Check if user has recent specific interactions
        from recommendations.models import UserBehavior
        from datetime import datetime, timedelta
        recent_behaviors = UserBehavior.objects.filter(
            user_id=user_id,
            timestamp__gte=datetime.now() - timedelta(hours=24)
        ).count()
        
        # Adjust weights based on recent activity
        if recent_behaviors > 5:
            # More weight to content-based if user has recent interactions
            cf_weight = 0.4
            cb_weight = 0.6
        else:
            cb_weight = 1 - cf_weight
        
        # Combine recommendations
        hybrid_scores = {}
        
        # Add collaborative filtering scores
        for product_id, score in cf_recs:
            hybrid_scores[product_id] = cf_weight * score
        
        # Add content-based scores
        for product_id, score in cb_recs:
            if product_id in hybrid_scores:
                hybrid_scores[product_id] += cb_weight * score
            else:
                hybrid_scores[product_id] = cb_weight * score
        
        # Sort by combined score
        final_recommendations = sorted(
            hybrid_scores.items(), 
            key=lambda x: x[1], 
            reverse=True
        )
        
        return final_recommendations[:n_recommendations]
    
    def get_recommendations_for_user(self, user_id, algorithm='hybrid', n_recommendations=10):
        """Get recommendations for a specific user"""
        # Build matrices if not already built
        if self.user_item_matrix is None:
            self.build_user_item_matrix()
        if self.product_features is None:
            self.build_product_features()
        
        if algorithm == 'collaborative_filtering':
            recommendations = self.collaborative_filtering_recommendations(user_id, n_recommendations)
        elif algorithm == 'content_based':
            recommendations = self.content_based_recommendations(user_id, n_recommendations)
        else:  # hybrid
            recommendations = self.hybrid_recommendations(user_id, n_recommendations)
        
        # Convert to product objects
        product_ids = [rec[0] for rec in recommendations]
        products = Product.objects.filter(id__in=product_ids)
        
        # Create result with scores
        result = []
        for product_id, score in recommendations:
            try:
                product = products.get(id=product_id)
                result.append({
                    'product': product,
                    'score': score,
                    'algorithm': algorithm
                })
            except Product.DoesNotExist:
                continue
        
        return result
    
    def update_recommendations(self):
        """Update all user recommendations"""
        # Clear existing recommendations
        UserRecommendation.objects.all().delete()
        
        # Get all users
        users = User.objects.all()
        
        for user in users:
            # Generate recommendations using different algorithms
            algorithms = ['collaborative_filtering', 'content_based', 'hybrid']
            
            for algorithm in algorithms:
                recommendations = self.get_recommendations_for_user(user.id, algorithm, 20)
                
                # Save recommendations
                for rec in recommendations:
                    UserRecommendation.objects.create(
                        user=user,
                        product=rec['product'],
                        score=rec['score'],
                        algorithm=algorithm
                    )
    
    def record_user_behavior(self, user_id, product_id, behavior_type, rating=None):
        """Record user behavior for recommendation learning"""
        try:
            user = User.objects.get(id=user_id)
            product = Product.objects.get(id=product_id)
            
            UserBehavior.objects.create(
                user=user,
                product=product,
                behavior_type=behavior_type,
                rating=rating
            )
            
            # Update recommendations periodically
            # In production, you might want to do this asynchronously
            if UserBehavior.objects.count() % 100 == 0:  # Update every 100 behaviors
                self.update_recommendations()
                
        except (User.DoesNotExist, Product.DoesNotExist):
            pass 
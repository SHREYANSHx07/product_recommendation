from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from store.models import Product
from .models import UserBehavior, UserRecommendation, RecommendationModel
from .engine import RecommendationEngine
import json
from django.db import models

@login_required
def api_recommendations(request):
    """API endpoint for getting user recommendations"""
    algorithm = request.GET.get('algorithm', 'hybrid')
    n_recommendations = int(request.GET.get('n', 10))
    
    engine = RecommendationEngine()
    recommendations = engine.get_recommendations_for_user(
        request.user.id,
        algorithm=algorithm,
        n_recommendations=n_recommendations
    )
    
    # Convert to JSON-serializable format
    recommendations_data = []
    for rec in recommendations:
        recommendations_data.append({
            'product_id': rec['product'].id,
            'product_name': rec['product'].name,
            'product_price': float(rec['product'].price),
            'product_image': rec['product'].image.url if rec['product'].image else None,
            'score': rec['score'],
            'algorithm': rec['algorithm']
        })
    
    return JsonResponse({
        'success': True,
        'recommendations': recommendations_data,
        'algorithm': algorithm,
        'count': len(recommendations_data)
    })

@csrf_exempt
@login_required
def api_record_behavior(request):
    """API endpoint for recording user behavior"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            product_id = data.get('product_id')
            behavior_type = data.get('behavior_type')
            rating = data.get('rating')
            
            if not product_id or not behavior_type:
                return JsonResponse({
                    'success': False,
                    'error': 'product_id and behavior_type are required'
                }, status=400)
            
            try:
                product = Product.objects.get(id=product_id)
            except Product.DoesNotExist:
                return JsonResponse({
                    'success': False,
                    'error': 'Product not found'
                }, status=404)
            
            # Record behavior
            UserBehavior.objects.create(
                user=request.user,
                product=product,
                behavior_type=behavior_type,
                rating=rating
            )
            
            return JsonResponse({
                'success': True,
                'message': 'Behavior recorded successfully'
            })
            
        except json.JSONDecodeError:
            return JsonResponse({
                'success': False,
                'error': 'Invalid JSON'
            }, status=400)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)
    
    return JsonResponse({
        'success': False,
        'error': 'Only POST method allowed'
    }, status=405)

@login_required
def api_user_behaviors(request):
    """API endpoint for getting user behaviors"""
    behaviors = UserBehavior.objects.filter(user=request.user).select_related('product')
    
    behaviors_data = []
    for behavior in behaviors:
        behaviors_data.append({
            'id': behavior.id,
            'product_id': behavior.product.id,
            'product_name': behavior.product.name,
            'behavior_type': behavior.behavior_type,
            'rating': behavior.rating,
            'timestamp': behavior.timestamp.isoformat()
        })
    
    return JsonResponse({
        'success': True,
        'behaviors': behaviors_data,
        'count': len(behaviors_data)
    })

@login_required
def api_similar_products(request, product_id):
    """API endpoint for getting similar products"""
    try:
        product = Product.objects.get(id=product_id)
    except Product.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Product not found'
        }, status=404)
    
    engine = RecommendationEngine()
    engine.calculate_product_similarities()
    
    if engine.product_similarity_matrix is None:
        return JsonResponse({
            'success': False,
            'error': 'Product similarity matrix not available'
        }, status=500)
    
    # Get product index
    products = Product.objects.all()
    try:
        product_idx = list(products.values_list('id', flat=True)).index(product_id)
    except ValueError:
        return JsonResponse({
            'success': False,
            'error': 'Product not found in similarity matrix'
        }, status=404)
    
    # Get similar products
    similarities = engine.product_similarity_matrix[product_idx]
    similar_indices = similarities.argsort()[::-1][1:11]  # Top 10 similar products
    
    similar_products = []
    for idx in similar_indices:
        similar_product = products[idx]
        similar_products.append({
            'product_id': similar_product.id,
            'product_name': similar_product.name,
            'product_price': float(similar_product.price),
            'product_image': similar_product.image.url if similar_product.image else None,
            'similarity_score': float(similarities[idx])
        })
    
    return JsonResponse({
        'success': True,
        'similar_products': similar_products,
        'count': len(similar_products)
    })

@login_required
def api_recommendation_stats(request):
    """API endpoint for getting recommendation statistics"""
    # Get user's recommendation history
    recommendations = UserRecommendation.objects.filter(user=request.user)
    
    # Count by algorithm
    algorithm_counts = {}
    for rec in recommendations:
        algorithm = rec.algorithm
        if algorithm not in algorithm_counts:
            algorithm_counts[algorithm] = 0
        algorithm_counts[algorithm] += 1
    
    # Get average scores by algorithm
    algorithm_scores = {}
    for algorithm in algorithm_counts.keys():
        avg_score = recommendations.filter(algorithm=algorithm).aggregate(
            avg_score=models.Avg('score')
        )['avg_score']
        algorithm_scores[algorithm] = float(avg_score) if avg_score else 0.0
    
    # Get user behavior statistics
    behaviors = UserBehavior.objects.filter(user=request.user)
    behavior_counts = {}
    for behavior in behaviors:
        behavior_type = behavior.behavior_type
        if behavior_type not in behavior_counts:
            behavior_counts[behavior_type] = 0
        behavior_counts[behavior_type] += 1
    
    return JsonResponse({
        'success': True,
        'stats': {
            'total_recommendations': recommendations.count(),
            'algorithm_counts': algorithm_counts,
            'algorithm_scores': algorithm_scores,
            'behavior_counts': behavior_counts,
            'total_behaviors': behaviors.count()
        }
    })

@login_required
def recommendation_dashboard(request):
    """Dashboard for viewing recommendation system status - Admin only"""
    # Check if user is admin
    if not request.user.is_staff:
        from django.shortcuts import redirect
        from django.contrib import messages
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('product_list')
    engine = RecommendationEngine()
    
    # Get recommendation statistics
    total_recommendations = UserRecommendation.objects.count()
    total_behaviors = UserBehavior.objects.count()
    total_users = User.objects.count()
    total_products = Product.objects.count()
    
    # Get user's recent recommendations
    user_recommendations = UserRecommendation.objects.filter(
        user=request.user
    ).select_related('product').order_by('-created_at')[:10]
    
    # Get user's recent behaviors
    user_behaviors = UserBehavior.objects.filter(
        user=request.user
    ).select_related('product').order_by('-timestamp')[:10]
    
    # Check if Cython optimizations are available
    try:
        from .cython_optimizations import cosine_similarity_cython
        cython_available = True
    except ImportError:
        cython_available = False
    
    context = {
        'total_recommendations': total_recommendations,
        'total_behaviors': total_behaviors,
        'total_users': total_users,
        'total_products': total_products,
        'user_recommendations': user_recommendations,
        'user_behaviors': user_behaviors,
        'cython_available': cython_available,
    }
    
    return render(request, 'recommendations/dashboard.html', context)

@login_required
def api_update_recommendations(request):
    """API endpoint for manually updating recommendations"""
    if request.method == 'POST':
        try:
            engine = RecommendationEngine()
            engine.update_recommendations()
            
            return JsonResponse({
                'success': True,
                'message': 'Recommendations updated successfully'
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)
    
    return JsonResponse({
        'success': False,
        'error': 'Only POST method allowed'
    }, status=405)

@login_required
def api_model_status(request):
    """API endpoint for getting recommendation model status"""
    models = RecommendationModel.objects.all()
    
    models_data = []
    for model in models:
        models_data.append({
            'id': model.id,
            'name': model.name,
            'model_type': model.model_type,
            'is_active': model.is_active,
            'accuracy': model.accuracy,
            'created_at': model.created_at.isoformat(),
            'updated_at': model.updated_at.isoformat()
        })
    
    return JsonResponse({
        'success': True,
        'models': models_data,
        'count': len(models_data)
    })

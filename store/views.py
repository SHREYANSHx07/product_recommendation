from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Product, Category, Cart, CartItem, Order, OrderItem, Review
from recommendations.engine import RecommendationEngine
from recommendations.models import UserBehavior
from .forms import UserRegistrationForm, UserLoginForm
import json

def product_list(request):
    """Display all products with filtering and search"""
    products = Product.objects.select_related('category').all()
    
    # Get featured products (high-rated products)
    featured_products = Product.objects.filter(rating__gte=4.0).order_by('-rating', '-num_reviews')[:6]
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) | 
            Q(description__icontains=search_query) |
            Q(category__name__icontains=search_query)
        )
        
        # Record search behavior if user is authenticated
        if request.user.is_authenticated:
            # Record search behavior for each product in results
            for product in products[:10]:  # Limit to first 10 to avoid too many records
                UserBehavior.objects.create(
                    user=request.user,
                    product=product,
                    behavior_type='view'
                )
    
    # Category filter
    category_id = request.GET.get('category', '')
    if category_id:
        products = products.filter(category_id=category_id)
    
    # Price filter
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)
    
    # Sorting
    sort_by = request.GET.get('sort', 'name')
    if sort_by == 'price_low':
        products = products.order_by('price')
    elif sort_by == 'price_high':
        products = products.order_by('-price')
    elif sort_by == 'rating':
        products = products.order_by('-rating')
    elif sort_by == 'newest':
        products = products.order_by('-created_at')
    else:
        products = products.order_by('name')
    
    # Pagination
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get categories for filter
    categories = Category.objects.all()
    
    # Record general browsing behavior if user is authenticated
    if request.user.is_authenticated and not search_query and not category_id:
        # Record view behavior for featured products
        for product in featured_products:
            UserBehavior.objects.create(
                user=request.user,
                product=product,
                behavior_type='view'
            )
    
    context = {
        'products': page_obj,
        'featured_products': featured_products,
        'categories': categories,
        'search_query': search_query,
        'selected_category': category_id,
        'min_price': min_price,
        'max_price': max_price,
        'sort_by': sort_by,
    }
    
    return render(request, 'store/product_list.html', context)

def product_detail(request, product_id):
    """Display product details and recommendations"""
    product = get_object_or_404(Product, id=product_id)
    
    # Record view behavior if user is authenticated
    if request.user.is_authenticated:
        UserBehavior.objects.create(
            user=request.user,
            product=product,
            behavior_type='view'
        )
    
    # Get related products
    related_products = Product.objects.filter(
        category=product.category
    ).exclude(id=product.id)[:4]
    
    # Get recommendations if user is authenticated
    recommendations = []
    if request.user.is_authenticated:
        engine = RecommendationEngine()
        recommendations = engine.get_recommendations_for_user(
            request.user.id, 
            algorithm='hybrid', 
            n_recommendations=4
        )
    
    # Get reviews
    reviews = Review.objects.filter(product=product).select_related('user').order_by('-created_at')
    
    context = {
        'product': product,
        'related_products': related_products,
        'recommendations': recommendations,
        'reviews': reviews,
    }
    
    return render(request, 'store/product_detail.html', context)

@login_required
def add_to_cart(request, product_id):
    """Add product to cart"""
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        quantity = int(request.POST.get('quantity', 1))
        
        # Get or create cart
        cart, created = Cart.objects.get_or_create(user=request.user)
        
        # Check if product is already in cart
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity}
        )
        
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        
        # Record behavior
        UserBehavior.objects.create(
            user=request.user,
            product=product,
            behavior_type='add_to_cart'
        )
        
        messages.success(request, f'{product.name} added to cart!')
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': f'{product.name} added to cart!',
                'cart_count': cart.item_count
            })
        
        return redirect('cart')
    
    return redirect('product_detail', product_id=product_id)

@login_required
def cart_view(request):
    """Display user's cart"""
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.select_related('product').all()
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
    }
    
    return render(request, 'store/cart.html', context)

@login_required
def update_cart_item(request, item_id):
    """Update cart item quantity"""
    if request.method == 'POST':
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        quantity = int(request.POST.get('quantity', 1))
        
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
        else:
            cart_item.delete()
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'cart_total': cart_item.cart.total_price,
                'item_total': cart_item.total_price,
            })
    
    return redirect('cart')

@login_required
def remove_cart_item(request, item_id):
    """Remove item from cart"""
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    cart_item.delete()
    
    messages.success(request, 'Item removed from cart!')
    return redirect('cart')

@login_required
def checkout(request):
    """Checkout process"""
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.select_related('product').all()
    
    if not cart_items:
        messages.warning(request, 'Your cart is empty!')
        return redirect('product_list')
    
    if request.method == 'POST':
        shipping_address = request.POST.get('shipping_address', '')
        
        if not shipping_address:
            messages.error(request, 'Please provide a shipping address!')
            return render(request, 'store/checkout.html', {'cart': cart, 'cart_items': cart_items})
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            total_amount=cart.total_price,
            shipping_address=shipping_address
        )
        
        # Create order items
        for cart_item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                price=cart_item.product.price
            )
            
            # Record purchase behavior
            UserBehavior.objects.create(
                user=request.user,
                product=cart_item.product,
                behavior_type='purchase'
            )
        
        # Clear cart
        cart.delete()
        
        messages.success(request, f'Order placed successfully! Order ID: {order.order_id}')
        return redirect('order_detail', order_id=order.order_id)
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
    }
    
    return render(request, 'store/checkout.html', context)

@login_required
def order_list(request):
    """Display user's orders"""
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'orders': orders,
    }
    
    return render(request, 'store/order_list.html', context)

@login_required
def order_detail(request, order_id):
    """Display order details"""
    order = get_object_or_404(Order, order_id=order_id, user=request.user)
    order_items = order.items.select_related('product').all()
    
    context = {
        'order': order,
        'order_items': order_items,
    }
    
    return render(request, 'store/order_detail.html', context)

@login_required
def add_review(request, product_id):
    """Add product review"""
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        rating = int(request.POST.get('rating', 5))
        comment = request.POST.get('comment', '')
        
        # Check if user already reviewed this product
        review, created = Review.objects.get_or_create(
            user=request.user,
            product=product,
            defaults={'rating': rating, 'comment': comment}
        )
        
        if not created:
            review.rating = rating
            review.comment = comment
            review.save()
        
        # Record behavior
        UserBehavior.objects.create(
            user=request.user,
            product=product,
            behavior_type='review',
            rating=rating
        )
        
        messages.success(request, 'Review submitted successfully!')
        return redirect('product_detail', product_id=product_id)
    
    return redirect('product_detail', product_id=product_id)

@login_required
def like_product(request, product_id):
    """Like a product"""
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        
        UserBehavior.objects.create(
            user=request.user,
            product=product,
            behavior_type='like'
        )
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': True})
        
        messages.success(request, f'You liked {product.name}!')
        return redirect('product_detail', product_id=product_id)
    
    return redirect('product_detail', product_id=product_id)

@login_required
def dislike_product(request, product_id):
    """Dislike a product"""
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        
        UserBehavior.objects.create(
            user=request.user,
            product=product,
            behavior_type='dislike'
        )
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': True})
        
        messages.success(request, f'You disliked {product.name}!')
        return redirect('product_detail', product_id=product_id)
    
    return redirect('product_detail', product_id=product_id)

def recommendations_view(request):
    """Display personalized recommendations"""
    if not request.user.is_authenticated:
        messages.warning(request, 'Please login to see personalized recommendations!')
        return redirect('login')
    
    engine = RecommendationEngine()
    
    # Get recommendations using different algorithms
    cf_recommendations = engine.get_recommendations_for_user(
        request.user.id, 
        algorithm='collaborative_filtering', 
        n_recommendations=6
    )
    
    cb_recommendations = engine.get_recommendations_for_user(
        request.user.id, 
        algorithm='content_based', 
        n_recommendations=6
    )
    
    hybrid_recommendations = engine.get_recommendations_for_user(
        request.user.id, 
        algorithm='hybrid', 
        n_recommendations=6
    )
    
    context = {
        'cf_recommendations': cf_recommendations,
        'cb_recommendations': cb_recommendations,
        'hybrid_recommendations': hybrid_recommendations,
    }
    
    return render(request, 'store/recommendations.html', context)

def user_register(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('product_list')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome {user.first_name}! Your account has been created successfully.')
            return redirect('product_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'store/register.html', {'form': form})

def user_login(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('product_list')
    
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            remember_me = form.cleaned_data.get('remember_me', False)
            
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                if not remember_me:
                    # Set session to expire when browser closes
                    request.session.set_expiry(0)
                messages.success(request, f'Welcome back, {user.first_name}!')
                return redirect('product_list')
            else:
                messages.error(request, 'Invalid username or password.')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserLoginForm()
    
    return render(request, 'store/login.html', {'form': form})

def user_logout(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('product_list')

def user_profile(request):
    """User profile view"""
    if not request.user.is_authenticated:
        return redirect('user_login')
    
    # Get user's orders
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    
    # Get user's recent behaviors
    recent_behaviors = UserBehavior.objects.filter(user=request.user).order_by('-timestamp')[:10]
    
    context = {
        'orders': orders,
        'recent_behaviors': recent_behaviors,
    }
    
    return render(request, 'store/profile.html', context)

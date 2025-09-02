from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from store.models import Category, Product, Review
from recommendations.models import UserBehavior
import random
from decimal import Decimal

class Command(BaseCommand):
    help = 'Populate database with sample data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')
        
        # Create categories
        categories_data = [
            {'name': 'Electronics', 'description': 'Latest electronic gadgets and devices'},
            {'name': 'Books', 'description': 'Fiction and non-fiction books'},
            {'name': 'Clothing', 'description': 'Fashion and apparel'},
            {'name': 'Home & Garden', 'description': 'Home improvement and garden supplies'},
            {'name': 'Sports', 'description': 'Sports equipment and accessories'},
            {'name': 'Toys & Games', 'description': 'Entertainment for all ages'},
            {'name': 'Beauty & Health', 'description': 'Beauty products and health supplements'},
            {'name': 'Automotive', 'description': 'Car accessories and maintenance'},
        ]
        
        categories = []
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={'description': cat_data['description']}
            )
            categories.append(category)
            if created:
                self.stdout.write(f'Created category: {category.name}')
        
        # Create products with image URLs
        products_data = [
            # Electronics
            {'name': 'iPhone 15 Pro', 'description': 'Latest iPhone with advanced camera system and A17 Pro chip', 'price': 999.99, 'category': 'Electronics', 'stock': 50, 'image_url': 'https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=400'},
            {'name': 'MacBook Air M2', 'description': 'Ultra-thin laptop with M2 chip for incredible performance', 'price': 1199.99, 'category': 'Electronics', 'stock': 30, 'image_url': 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=400'},
            {'name': 'Sony WH-1000XM5', 'description': 'Premium noise-cancelling wireless headphones', 'price': 349.99, 'category': 'Electronics', 'stock': 75, 'image_url': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400'},
            {'name': 'Apple Watch Series 9', 'description': 'Advanced health monitoring and fitness tracking', 'price': 399.99, 'category': 'Electronics', 'stock': 60, 'image_url': 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400'},
            {'name': 'iPad Air', 'description': 'Powerful tablet with M1 chip and stunning display', 'price': 599.99, 'category': 'Electronics', 'stock': 40, 'image_url': 'https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=400'},
            {'name': 'Samsung Galaxy S24', 'description': 'Android flagship with AI features and excellent camera', 'price': 899.99, 'category': 'Electronics', 'stock': 45, 'image_url': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400'},
            {'name': 'DJI Mini 3 Pro', 'description': 'Compact drone with 4K camera and obstacle avoidance', 'price': 759.99, 'category': 'Electronics', 'stock': 25, 'image_url': 'https://images.unsplash.com/photo-1579829366248-204fe8413f31?w=400'},
            {'name': 'Nintendo Switch OLED', 'description': 'Gaming console with vibrant OLED display', 'price': 349.99, 'category': 'Electronics', 'stock': 80, 'image_url': 'https://images.unsplash.com/photo-1578303512597-81e6cc155b3e?w=400'},
            {'name': 'Sony PlayStation 5', 'description': 'Next-gen gaming console with 4K graphics', 'price': 499.99, 'category': 'Electronics', 'stock': 35, 'image_url': 'https://images.unsplash.com/photo-1606813907291-d86efa9b94db?w=400'},
            {'name': 'Microsoft Xbox Series X', 'description': 'Powerful gaming console with 4K gaming', 'price': 499.99, 'category': 'Electronics', 'stock': 30, 'image_url': 'https://images.unsplash.com/photo-1606813907291-d86efa9b94db?w=400'},
            {'name': 'Canon EOS R6', 'description': 'Professional mirrorless camera with 4K video', 'price': 2499.99, 'category': 'Electronics', 'stock': 20, 'image_url': 'https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=400'},
            {'name': 'Bose QuietComfort 45', 'description': 'Premium wireless noise-cancelling headphones', 'price': 329.99, 'category': 'Electronics', 'stock': 55, 'image_url': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400'},
            
            # Books
            {'name': 'The Midnight Library', 'description': 'A novel about infinite possibilities and second chances', 'price': 24.99, 'category': 'Books', 'stock': 150, 'image_url': 'https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=400'},
            {'name': 'Atomic Habits', 'description': 'Transform your life with tiny changes and remarkable results', 'price': 19.99, 'category': 'Books', 'stock': 200, 'image_url': 'https://images.unsplash.com/photo-1481627834876-b7833e8f5570?w=400'},
            {'name': 'The Psychology of Money', 'description': 'Timeless lessons on wealth, greed, and happiness', 'price': 22.99, 'category': 'Books', 'stock': 120, 'image_url': 'https://images.unsplash.com/photo-1589829085413-56de8ae18c73?w=400'},
            {'name': 'Sapiens', 'description': 'A brief history of humankind', 'price': 29.99, 'category': 'Books', 'stock': 100, 'image_url': 'https://images.unsplash.com/photo-1512820790803-83ca734da794?w=400'},
            {'name': 'The Alchemist', 'description': 'A magical story about following your dreams', 'price': 16.99, 'category': 'Books', 'stock': 180, 'image_url': 'https://images.unsplash.com/photo-1541963463532-d68292c34b19?w=400'},
            {'name': 'Rich Dad Poor Dad', 'description': 'What the rich teach their kids about money', 'price': 18.99, 'category': 'Books', 'stock': 160, 'image_url': 'https://images.unsplash.com/photo-1589829085413-56de8ae18c73?w=400'},
            {'name': 'The 7 Habits of Highly Effective People', 'description': 'Powerful lessons in personal change', 'price': 26.99, 'category': 'Books', 'stock': 140, 'image_url': 'https://images.unsplash.com/photo-1481627834876-b7833e8f5570?w=400'},
            {'name': 'Think and Grow Rich', 'description': 'Classic book on success and wealth building', 'price': 14.99, 'category': 'Books', 'stock': 120, 'image_url': 'https://images.unsplash.com/photo-1589829085413-56de8ae18c73?w=400'},
            {'name': 'The Power of Now', 'description': 'A guide to spiritual enlightenment', 'price': 21.99, 'category': 'Books', 'stock': 90, 'image_url': 'https://images.unsplash.com/photo-1512820790803-83ca734da794?w=400'},
            {'name': 'The Four Agreements', 'description': 'A practical guide to personal freedom', 'price': 17.99, 'category': 'Books', 'stock': 110, 'image_url': 'https://images.unsplash.com/photo-1481627834876-b7833e8f5570?w=400'},
            
            # Clothing
            {'name': 'Levi\'s 501 Jeans', 'description': 'Classic straight-fit denim jeans for everyday wear', 'price': 89.99, 'category': 'Clothing', 'stock': 100, 'image_url': 'https://images.unsplash.com/photo-1542272604-787c3835535d?w=400'},
            {'name': 'Nike Air Max 270', 'description': 'Comfortable running shoes with Air Max technology', 'price': 149.99, 'category': 'Clothing', 'stock': 80, 'image_url': 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400'},
            {'name': 'Adidas Ultraboost 22', 'description': 'Premium running shoes with responsive cushioning', 'price': 179.99, 'category': 'Clothing', 'stock': 60, 'image_url': 'https://images.unsplash.com/photo-1608231387042-66d1773070a5?w=400'},
            {'name': 'Zara Summer Dress', 'description': 'Elegant floral summer dress perfect for any occasion', 'price': 79.99, 'category': 'Clothing', 'stock': 50, 'image_url': 'https://images.unsplash.com/photo-1515372039744-b8f02a3ae446?w=400'},
            {'name': 'North Face Winter Jacket', 'description': 'Warm and waterproof winter jacket for extreme weather', 'price': 299.99, 'category': 'Clothing', 'stock': 40, 'image_url': 'https://images.unsplash.com/photo-1551028719-00167b16eac5?w=400'},
            {'name': 'Uniqlo Cotton T-Shirt', 'description': 'Soft and comfortable cotton t-shirt in various colors', 'price': 19.99, 'category': 'Clothing', 'stock': 200, 'image_url': 'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=400'},
            {'name': 'H&M Blazer', 'description': 'Professional blazer perfect for office and formal events', 'price': 89.99, 'category': 'Clothing', 'stock': 70, 'image_url': 'https://images.unsplash.com/photo-1594633312681-425c7b97ccd1?w=400'},
            {'name': 'Converse Chuck Taylor', 'description': 'Iconic canvas sneakers with timeless design', 'price': 69.99, 'category': 'Clothing', 'stock': 120, 'image_url': 'https://images.unsplash.com/photo-1607522370275-f14206abe5d3?w=400'},
            {'name': 'Nike Air Jordan 1', 'description': 'Classic basketball shoes with iconic design', 'price': 169.99, 'category': 'Clothing', 'stock': 45, 'image_url': 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400'},
            {'name': 'Adidas Stan Smith', 'description': 'Timeless tennis shoes with clean design', 'price': 89.99, 'category': 'Clothing', 'stock': 85, 'image_url': 'https://images.unsplash.com/photo-1608231387042-66d1773070a5?w=400'},
            {'name': 'Vans Old Skool', 'description': 'Classic skate shoes with side stripe', 'price': 59.99, 'category': 'Clothing', 'stock': 95, 'image_url': 'https://images.unsplash.com/photo-1607522370275-f14206abe5d3?w=400'},
            {'name': 'New Balance 990', 'description': 'Premium running shoes with superior comfort', 'price': 189.99, 'category': 'Clothing', 'stock': 55, 'image_url': 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400'},
            
            # Home & Garden
            {'name': 'IKEA Kallax Shelf', 'description': 'Versatile storage shelf unit for any room', 'price': 89.99, 'category': 'Home & Garden', 'stock': 45, 'image_url': 'https://images.unsplash.com/photo-1586023492125-27b2c045efd7?w=400'},
            {'name': 'KitchenAid Stand Mixer', 'description': 'Professional stand mixer for all your baking needs', 'price': 399.99, 'category': 'Home & Garden', 'stock': 30, 'image_url': 'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=400'},
            {'name': 'Philips Hue Smart Bulbs', 'description': 'Smart LED bulbs with voice control and automation', 'price': 79.99, 'category': 'Home & Garden', 'stock': 100, 'image_url': 'https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=400'},
            {'name': 'Dyson V15 Detect', 'description': 'Cordless vacuum with laser dust detection', 'price': 699.99, 'category': 'Home & Garden', 'stock': 25, 'image_url': 'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400'},
            {'name': 'Instant Pot Duo', 'description': '7-in-1 electric pressure cooker for quick meals', 'price': 119.99, 'category': 'Home & Garden', 'stock': 80, 'image_url': 'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=400'},
            {'name': 'Succulent Plant Set', 'description': 'Low-maintenance succulent plants for home decoration', 'price': 39.99, 'category': 'Home & Garden', 'stock': 60, 'image_url': 'https://images.unsplash.com/photo-1416879595882-3373a0480b5b?w=400'},
            {'name': 'Yankee Candle Set', 'description': 'Fragrant candles for creating a cozy atmosphere', 'price': 49.99, 'category': 'Home & Garden', 'stock': 90, 'image_url': 'https://images.unsplash.com/photo-1603006905005-6a2c4c4c4c4c?w=400'},
            {'name': 'Bamboo Cutting Board', 'description': 'Eco-friendly cutting board for kitchen use', 'price': 29.99, 'category': 'Home & Garden', 'stock': 150, 'image_url': 'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=400'},
            {'name': 'Nest Learning Thermostat', 'description': 'Smart thermostat that learns your preferences', 'price': 249.99, 'category': 'Home & Garden', 'stock': 40, 'image_url': 'https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=400'},
            {'name': 'Ring Video Doorbell', 'description': 'Smart doorbell with HD video and motion detection', 'price': 199.99, 'category': 'Home & Garden', 'stock': 35, 'image_url': 'https://images.unsplash.com/photo-1574944985070-8b3ebc2dfade?w=400'},
            {'name': 'Roomba i7+ Robot Vacuum', 'description': 'Self-emptying robot vacuum with smart mapping', 'price': 799.99, 'category': 'Home & Garden', 'stock': 20, 'image_url': 'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400'},
            {'name': 'Weber Spirit Grill', 'description': 'Premium gas grill for outdoor cooking', 'price': 449.99, 'category': 'Home & Garden', 'stock': 25, 'image_url': 'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=400'},
            
            # Sports
            {'name': 'Wilson Tennis Racket', 'description': 'Professional tennis racket for competitive play', 'price': 199.99, 'category': 'Sports', 'stock': 35, 'image_url': 'https://images.unsplash.com/photo-1551698618-1dfe5d97d256?w=400'},
            {'name': 'Spalding Basketball', 'description': 'Official size basketball for indoor and outdoor play', 'price': 59.99, 'category': 'Sports', 'stock': 70, 'image_url': 'https://images.unsplash.com/photo-1546519638-68e109498ffc?w=400'},
            {'name': 'Lululemon Yoga Mat', 'description': 'Premium non-slip yoga mat for all types of yoga', 'price': 89.99, 'category': 'Sports', 'stock': 100, 'image_url': 'https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?w=400'},
            {'name': 'Nike Soccer Ball', 'description': 'Professional soccer ball for training and matches', 'price': 79.99, 'category': 'Sports', 'stock': 50, 'image_url': 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=400'},
            {'name': 'Bowflex SelectTech Dumbbells', 'description': 'Adjustable dumbbells for home gym workouts', 'price': 399.99, 'category': 'Sports', 'stock': 20, 'image_url': 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=400'},
            {'name': 'Garmin Forerunner 945', 'description': 'Advanced GPS running watch with heart rate monitoring', 'price': 599.99, 'category': 'Sports', 'stock': 30, 'image_url': 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400'},
            {'name': 'Resistance Band Set', 'description': 'Complete set of resistance bands for strength training', 'price': 39.99, 'category': 'Sports', 'stock': 120, 'image_url': 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=400'},
            {'name': 'GoPro Hero 11', 'description': 'Action camera for capturing sports and adventures', 'price': 399.99, 'category': 'Sports', 'stock': 40, 'image_url': 'https://images.unsplash.com/photo-1574944985070-8b3ebc2dfade?w=400'},
            {'name': 'Peloton Bike', 'description': 'Interactive indoor cycling bike with live classes', 'price': 1495.99, 'category': 'Sports', 'stock': 15, 'image_url': 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=400'},
            {'name': 'Under Armour Running Shoes', 'description': 'Lightweight running shoes with superior cushioning', 'price': 129.99, 'category': 'Sports', 'stock': 65, 'image_url': 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400'},
            {'name': 'Adidas Training Shorts', 'description': 'Comfortable athletic shorts for workouts', 'price': 34.99, 'category': 'Sports', 'stock': 85, 'image_url': 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=400'},
            {'name': 'Nike Dri-FIT Shirt', 'description': 'Moisture-wicking athletic shirt for performance', 'price': 44.99, 'category': 'Sports', 'stock': 75, 'image_url': 'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=400'},
            
            # Toys & Games
            {'name': 'LEGO Star Wars Set', 'description': 'Detailed LEGO set featuring iconic Star Wars scenes', 'price': 79.99, 'category': 'Toys & Games', 'stock': 60, 'image_url': 'https://images.unsplash.com/photo-1587654780291-39c9404d746b?w=400'},
            {'name': 'Monopoly Board Game', 'description': 'Classic board game of buying and trading properties', 'price': 29.99, 'category': 'Toys & Games', 'stock': 100, 'image_url': 'https://images.unsplash.com/photo-1610890716171-6b1bb98ffd09?w=400'},
            {'name': 'Nintendo Switch Games Bundle', 'description': 'Collection of popular Nintendo Switch games', 'price': 199.99, 'category': 'Toys & Games', 'stock': 45, 'image_url': 'https://images.unsplash.com/photo-1578303512597-81e6cc155b3e?w=400'},
            {'name': '1000-Piece Puzzle', 'description': 'Beautiful landscape puzzle for hours of entertainment', 'price': 24.99, 'category': 'Toys & Games', 'stock': 80, 'image_url': 'https://images.unsplash.com/photo-1610890716171-6b1bb98ffd09?w=400'},
            {'name': 'Remote Control Car', 'description': 'High-speed remote control car with realistic design', 'price': 89.99, 'category': 'Toys & Games', 'stock': 55, 'image_url': 'https://images.unsplash.com/photo-1574944985070-8b3ebc2dfade?w=400'},
            {'name': 'Art Supplies Kit', 'description': 'Complete art kit with paints, brushes, and canvas', 'price': 49.99, 'category': 'Toys & Games', 'stock': 70, 'image_url': 'https://images.unsplash.com/photo-1513364776144-60967b0f800f?w=400'},
            {'name': 'Chess Set', 'description': 'Beautiful wooden chess set for strategic gameplay', 'price': 69.99, 'category': 'Toys & Games', 'stock': 40, 'image_url': 'https://images.unsplash.com/photo-1610890716171-6b1bb98ffd09?w=400'},
            {'name': 'Building Blocks Set', 'description': 'Creative building blocks for endless construction fun', 'price': 39.99, 'category': 'Toys & Games', 'stock': 90, 'image_url': 'https://images.unsplash.com/photo-1587654780291-39c9404d746b?w=400'},
            {'name': 'Scrabble Board Game', 'description': 'Classic word game for family fun', 'price': 34.99, 'category': 'Toys & Games', 'stock': 65, 'image_url': 'https://images.unsplash.com/photo-1610890716171-6b1bb98ffd09?w=400'},
            {'name': 'Jenga Tower Game', 'description': 'Exciting stacking and balancing game', 'price': 19.99, 'category': 'Toys & Games', 'stock': 85, 'image_url': 'https://images.unsplash.com/photo-1610890716171-6b1bb98ffd09?w=400'},
            {'name': 'PlayStation 5 Games', 'description': 'Collection of popular PS5 games', 'price': 299.99, 'category': 'Toys & Games', 'stock': 30, 'image_url': 'https://images.unsplash.com/photo-1578303512597-81e6cc155b3e?w=400'},
            {'name': 'Xbox Series X Games', 'description': 'Collection of popular Xbox games', 'price': 299.99, 'category': 'Toys & Games', 'stock': 30, 'image_url': 'https://images.unsplash.com/photo-1578303512597-81e6cc155b3e?w=400'},
            
            # Beauty & Health
            {'name': 'Dyson Airwrap', 'description': 'Revolutionary hair styling tool with multiple attachments', 'price': 599.99, 'category': 'Beauty & Health', 'stock': 25, 'image_url': 'https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?w=400'},
            {'name': 'La Mer Moisturizer', 'description': 'Luxury face moisturizer with anti-aging properties', 'price': 349.99, 'category': 'Beauty & Health', 'stock': 30, 'image_url': 'https://images.unsplash.com/photo-1556228720-195a672e8a03?w=400'},
            {'name': 'Oral-B Electric Toothbrush', 'description': 'Smart electric toothbrush with Bluetooth connectivity', 'price': 199.99, 'category': 'Beauty & Health', 'stock': 80, 'image_url': 'https://images.unsplash.com/photo-1559591935-c6c92c6c2b9c?w=400'},
            {'name': 'Vitamix Blender', 'description': 'Professional blender for smoothies and food processing', 'price': 449.99, 'category': 'Beauty & Health', 'stock': 35, 'image_url': 'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=400'},
            {'name': 'Fitbit Charge 5', 'description': 'Advanced fitness tracker with health monitoring', 'price': 179.99, 'category': 'Beauty & Health', 'stock': 60, 'image_url': 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400'},
            {'name': 'L\'Oreal Skincare Set', 'description': 'Complete skincare routine for all skin types', 'price': 89.99, 'category': 'Beauty & Health', 'stock': 70, 'image_url': 'https://images.unsplash.com/photo-1556228720-195a672e8a03?w=400'},
            {'name': 'Philips Sonicare', 'description': 'Advanced sonic toothbrush for superior oral care', 'price': 159.99, 'category': 'Beauty & Health', 'stock': 65, 'image_url': 'https://images.unsplash.com/photo-1559591935-c6c92c6c2b9c?w=400'},
            {'name': 'Yoga Mat Premium', 'description': 'Extra thick yoga mat for comfort during practice', 'price': 79.99, 'category': 'Beauty & Health', 'stock': 85, 'image_url': 'https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?w=400'},
            {'name': 'Apple AirPods Pro', 'description': 'Wireless earbuds with active noise cancellation', 'price': 249.99, 'category': 'Beauty & Health', 'stock': 50, 'image_url': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400'},
            {'name': 'Samsung Galaxy Buds', 'description': 'Wireless earbuds with premium sound quality', 'price': 199.99, 'category': 'Beauty & Health', 'stock': 45, 'image_url': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400'},
            {'name': 'Beats Studio3 Headphones', 'description': 'Premium wireless headphones with noise cancellation', 'price': 349.99, 'category': 'Beauty & Health', 'stock': 40, 'image_url': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400'},
            {'name': 'Garmin Venu Smartwatch', 'description': 'Advanced smartwatch with health and fitness tracking', 'price': 399.99, 'category': 'Beauty & Health', 'stock': 35, 'image_url': 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400'},
            
            # Automotive
            {'name': 'Dash Cam Pro', 'description': 'High-definition dash camera with GPS tracking', 'price': 199.99, 'category': 'Automotive', 'stock': 45, 'image_url': 'https://images.unsplash.com/photo-1574944985070-8b3ebc2dfade?w=400'},
            {'name': 'Car Vacuum Cleaner', 'description': 'Portable vacuum cleaner for car interior cleaning', 'price': 79.99, 'category': 'Automotive', 'stock': 60, 'image_url': 'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400'},
            {'name': 'Jump Starter Pack', 'description': 'Portable jump starter with air compressor', 'price': 149.99, 'category': 'Automotive', 'stock': 40, 'image_url': 'https://images.unsplash.com/photo-1574944985070-8b3ebc2dfade?w=400'},
            {'name': 'Car Phone Mount', 'description': 'Universal phone mount for safe driving', 'price': 29.99, 'category': 'Automotive', 'stock': 120, 'image_url': 'https://images.unsplash.com/photo-1574944985070-8b3ebc2dfade?w=400'},
            {'name': 'LED Car Lights', 'description': 'Bright LED lights for better visibility', 'price': 89.99, 'category': 'Automotive', 'stock': 55, 'image_url': 'https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=400'},
            {'name': 'Car Organizer', 'description': 'Multi-compartment organizer for car storage', 'price': 39.99, 'category': 'Automotive', 'stock': 80, 'image_url': 'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400'},
            {'name': 'Bluetooth Car Adapter', 'description': 'Wireless Bluetooth adapter for car audio', 'price': 49.99, 'category': 'Automotive', 'stock': 70, 'image_url': 'https://images.unsplash.com/photo-1574944985070-8b3ebc2dfade?w=400'},
            {'name': 'Car Seat Covers', 'description': 'Comfortable and protective seat covers', 'price': 69.99, 'category': 'Automotive', 'stock': 65, 'image_url': 'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400'},
            {'name': 'Tire Pressure Monitor', 'description': 'Real-time tire pressure monitoring system', 'price': 89.99, 'category': 'Automotive', 'stock': 45, 'image_url': 'https://images.unsplash.com/photo-1574944985070-8b3ebc2dfade?w=400'},
            {'name': 'Car Air Freshener', 'description': 'Long-lasting car air freshener', 'price': 19.99, 'category': 'Automotive', 'stock': 100, 'image_url': 'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400'},
            {'name': 'Emergency Car Kit', 'description': 'Complete emergency kit for roadside assistance', 'price': 79.99, 'category': 'Automotive', 'stock': 50, 'image_url': 'https://images.unsplash.com/photo-1574944985070-8b3ebc2dfade?w=400'},
            {'name': 'Car Wash Kit', 'description': 'Professional car washing and detailing kit', 'price': 59.99, 'category': 'Automotive', 'stock': 55, 'image_url': 'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400'},
        ]
        
        products = []
        for prod_data in products_data:
            category = next(cat for cat in categories if cat.name == prod_data['category'])
            product, created = Product.objects.get_or_create(
                name=prod_data['name'],
                defaults={
                    'description': prod_data['description'],
                    'price': Decimal(str(prod_data['price'])),
                    'category': category,
                    'stock': prod_data['stock'],
                    'rating': random.uniform(3.5, 5.0),
                    'num_reviews': random.randint(5, 100),
                    'image_url': prod_data.get('image_url', '')
                }
            )
            products.append(product)
            if created:
                self.stdout.write(f'Created product: {product.name}')
        
        # Create users if they don't exist
        users_data = [
            {'username': 'john_doe', 'email': 'john@example.com'},
            {'username': 'jane_smith', 'email': 'jane@example.com'},
            {'username': 'mike_wilson', 'email': 'mike@example.com'},
            {'username': 'sarah_jones', 'email': 'sarah@example.com'},
            {'username': 'david_brown', 'email': 'david@example.com'},
            {'username': 'emma_davis', 'email': 'emma@example.com'},
            {'username': 'alex_johnson', 'email': 'alex@example.com'},
            {'username': 'lisa_wang', 'email': 'lisa@example.com'},
        ]
        
        users = []
        for user_data in users_data:
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults={'email': user_data['email']}
            )
            if created:
                user.set_password('password123')
                user.save()
                self.stdout.write(f'Created user: {user.username}')
            users.append(user)
        
        # Create reviews
        review_texts = [
            "Great product, highly recommended!",
            "Good quality for the price.",
            "Exactly what I was looking for.",
            "Fast delivery and good packaging.",
            "Not bad, but could be better.",
            "Excellent customer service!",
            "Love this product!",
            "Good value for money.",
            "Works as expected.",
            "Would buy again!",
            "Amazing quality and performance!",
            "Perfect for my needs.",
            "Great design and functionality.",
            "Highly satisfied with this purchase.",
            "Better than expected!",
        ]
        
        for product in products:
            # Create 5-15 reviews per product
            num_reviews = random.randint(5, 15)
            for _ in range(num_reviews):
                user = random.choice(users)
                rating = random.randint(3, 5)  # Mostly positive reviews
                comment = random.choice(review_texts)
                
                review, created = Review.objects.get_or_create(
                    user=user,
                    product=product,
                    defaults={
                        'rating': rating,
                        'comment': comment
                    }
                )
        
        # Create user behaviors for recommendation system
        behavior_types = ['view', 'add_to_cart', 'purchase', 'like', 'dislike']
        
        for user in users:
            # Each user interacts with 10-25 products
            num_interactions = random.randint(10, 25)
            user_products = random.sample(products, min(num_interactions, len(products)))
            
            for product in user_products:
                # Create multiple behaviors per product
                num_behaviors = random.randint(1, 4)
                for _ in range(num_behaviors):
                    behavior_type = random.choice(behavior_types)
                    rating = random.randint(1, 5) if behavior_type == 'review' else None
                    
                    UserBehavior.objects.get_or_create(
                        user=user,
                        product=product,
                        behavior_type=behavior_type,
                        defaults={'rating': rating}
                    )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created:\n'
                f'- {len(categories)} categories\n'
                f'- {len(products)} products\n'
                f'- {len(users)} users\n'
                f'- {Review.objects.count()} reviews\n'
                f'- {UserBehavior.objects.count()} user behaviors'
            )
        )
        
        self.stdout.write(
            self.style.WARNING(
                '\nDemo users created with password: password123\n'
                'You can now test the recommendation system!'
            )
        ) 
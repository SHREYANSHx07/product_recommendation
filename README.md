# SmartShop - AI-Powered E-commerce Platform

A modern Django-based e-commerce application featuring an intelligent product recommendation system with Cython optimizations for performance.

## 🚀 Features

### E-commerce Functionality
- **Product Catalog**: Browse products with advanced filtering and search
- **Shopping Cart**: Add, update, and manage cart items
- **User Authentication**: Secure login/logout system
- **Order Management**: Complete checkout process and order tracking
- **Reviews & Ratings**: User-generated product reviews and ratings
- **Responsive Design**: Modern, mobile-friendly UI with Bootstrap 5

### AI Recommendation System
- **Hybrid Recommendations**: Combines collaborative filtering and content-based analysis
- **Collaborative Filtering**: Finds users with similar preferences
- **Content-Based Filtering**: Analyzes product features and user preferences
- **Real-time Learning**: Continuously improves recommendations based on user behavior
- **Multiple Algorithms**: Compare different recommendation approaches

### Performance Optimizations
- **Cython Integration**: Optimized mathematical calculations for faster processing
- **Efficient Database Queries**: Optimized ORM queries with select_related and prefetch_related
- **Caching**: Intelligent caching for recommendation results
- **Asynchronous Processing**: Background tasks for recommendation updates

## 🛠️ Technology Stack

- **Backend**: Django 4.2, Python 3.9+
- **Database**: SQLite (development), PostgreSQL (production ready)
- **Frontend**: Bootstrap 5, JavaScript (ES6+), HTML5, CSS3
- **AI/ML**: scikit-learn, pandas, numpy
- **Performance**: Cython, optimized algorithms
- **Icons**: Font Awesome 6

## 📋 Prerequisites

- Python 3.9 or higher
- pip (Python package installer)
- Virtual environment (recommended)

## 🚀 Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd product@recommendation
   ```

2. **Create and activate virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Compile Cython optimizations**
   ```bash
   python setup.py build_ext --inplace
   ```

5. **Run database migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Populate with sample data**
   ```bash
   python manage.py populate_data
   ```

8. **Run the development server**
   ```bash
   python manage.py runserver
   ```

9. **Access the application**
   - Main site: http://127.0.0.1:8000/
   - Admin panel: http://127.0.0.1:8000/admin/

## 🎯 Usage

### Demo Accounts
The sample data includes demo users with the password `password123`:
- `john_doe`
- `jane_smith`
- `mike_wilson`
- `sarah_jones`
- `david_brown`

### Testing the Recommendation System

1. **Login with a demo account**
2. **Browse products** - Your views are tracked for recommendations
3. **Like/dislike products** - Provide feedback to improve recommendations
4. **Add items to cart** - Shopping behavior influences recommendations
5. **Write reviews** - Detailed feedback helps the system learn
6. **Check recommendations** - Visit the Recommendations page to see AI suggestions

### Admin Features

1. **Access admin panel** at `/admin/`
2. **Manage products, categories, and users**
3. **View recommendation analytics**
4. **Monitor user behaviors and interactions**

## 🏗️ Project Structure

```
product@recommendation/
├── ecommerce_project/          # Main Django project
├── store/                      # E-commerce app
│   ├── models.py              # Product, Category, Cart, Order models
│   ├── views.py               # E-commerce views
│   ├── urls.py                # URL routing
│   └── management/            # Custom management commands
├── recommendations/           # AI recommendation app
│   ├── models.py              # UserBehavior, Recommendation models
│   ├── engine.py              # Recommendation engine
│   ├── cython_optimizations.pyx  # Cython performance optimizations
│   └── views.py               # API endpoints
├── templates/                 # HTML templates
│   ├── base.html             # Base template
│   ├── store/                # Store templates
│   └── recommendations/      # Recommendation templates
├── static/                   # Static files
│   ├── css/                  # Custom CSS
│   └── js/                   # JavaScript files
├── media/                    # User-uploaded files
├── setup.py                  # Cython compilation setup
└── requirements.txt          # Python dependencies
```

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the project root:
```env
DEBUG=True
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///db.sqlite3
```

### Database Configuration
The project uses SQLite by default. For production, update `settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'your_db_name',
        'USER': 'your_db_user',
        'PASSWORD': 'your_db_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## 🧪 Testing

Run the test suite:
```bash
python manage.py test
```

## 📊 API Endpoints

### Recommendation APIs
- `GET /recommendations/api/recommendations/` - Get user recommendations
- `POST /recommendations/api/record-behavior/` - Record user behavior
- `GET /recommendations/api/user-behaviors/` - Get user behavior history
- `GET /recommendations/api/similar-products/<id>/` - Get similar products
- `GET /recommendations/api/stats/` - Get recommendation statistics

### Example API Usage
```javascript
// Get recommendations
fetch('/recommendations/api/recommendations/?algorithm=hybrid&n=10')
  .then(response => response.json())
  .then(data => console.log(data));

// Record behavior
fetch('/recommendations/api/record-behavior/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'X-CSRFToken': getCookie('csrftoken'),
  },
  body: JSON.stringify({
    product_id: 1,
    behavior_type: 'like'
  })
});
```

## 🔍 Recommendation Algorithms

### 1. Collaborative Filtering
- Finds users with similar preferences
- Recommends products liked by similar users
- Uses cosine similarity for user matching

### 2. Content-Based Filtering
- Analyzes product features (price, category, description)
- Creates user profiles based on preferences
- Recommends similar products

### 3. Hybrid Approach
- Combines both collaborative and content-based methods
- Weighted combination for optimal results
- Adapts based on available data

## ⚡ Performance Optimizations

### Cython Optimizations
- **Cosine Similarity**: Optimized vector similarity calculations
- **Matrix Operations**: Fast matrix multiplication and similarity computation
- **User Similarity Matrix**: Efficient user similarity calculations
- **Product Similarity Matrix**: Optimized product similarity computations

### Database Optimizations
- **Select Related**: Reduces database queries for foreign key relationships
- **Prefetch Related**: Efficient many-to-many relationship loading
- **Indexing**: Optimized database indexes for common queries

## 🚀 Deployment

### Production Setup
1. **Set DEBUG=False** in settings
2. **Configure production database**
3. **Set up static file serving**
4. **Configure web server (nginx + gunicorn)**
5. **Set up SSL certificates**

### Docker Deployment
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
RUN python setup.py build_ext --inplace
EXPOSE 8000
CMD ["gunicorn", "ecommerce_project.wsgi:application"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the documentation
- Review the code comments

## 🔮 Future Enhancements

- [ ] Real-time recommendation updates
- [ ] Advanced machine learning models
- [ ] A/B testing for recommendations
- [ ] Mobile app integration
- [ ] Social features and sharing
- [ ] Advanced analytics dashboard
- [ ] Multi-language support
- [ ] Payment gateway integration

---

**Built with ❤️ using Django and AI/ML technologies** 
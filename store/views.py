from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .telegram_bot import send_order_notification
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import json
from django.contrib import messages
from django.db.models import Q
from .models import Category, Product, Order, OrderItem, Review, ProductLike, ProductImage
from .forms import OrderForm, ReviewForm
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login, authenticate
from django.shortcuts import render, redirect
from datetime import datetime, timedelta
from django.utils import timezone  # Add this import

def index(request):
    """
    Homepage view that displays featured products and categories
    """
    categories = Category.objects.all()
    featured_products = Product.objects.filter(featured=True, available=True)[:8]
    
    context = {
        'category': categories,  # Changed from 'categorie'
        'products': featured_products,  # Changed from 'featured_product'
    }
    
    return render(request, 'store/index.html', context)

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, available=True)
    related_products = Product.objects.filter(category=product.category).exclude(id=product.id)[:4]
    
    context = {
        'product': product,
        'related_products': related_products,
    }
    return render(request, 'store/product_detail.html', context)

@login_required
def order_view(request):
    """
    Display the order form page where users can enter shipping and payment details
    """
    # You can pre-fill user information if available
    initial_data = {}
    if request.user.is_authenticated:
        if hasattr(request.user, 'email'):
            initial_data['email'] = request.user.email
        if hasattr(request.user, 'first_name') and hasattr(request.user, 'last_name'):
            initial_data['full_name'] = f"{request.user.first_name} {request.user.last_name}".strip()
    
    context = {
        'initial_data': initial_data
    }
    
    return render(request, 'store/order.html', context)

@login_required
def order(request):
    """
    Handle both displaying the order form and processing the order
    """
    if request.method == 'POST':
        # Process the order (same code as place_order)
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        city = request.POST.get('city')
        
        # Get cart data from hidden field
        import json
        order_items_json = request.POST.get('order_items_json', '[]')
        order_items = json.loads(order_items_json)
        
        # Get total from hidden field
        total_price = float(request.POST.get('order_total_value', 0))
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            full_name=full_name,
            email=email,
            phone=phone,
            address=address,
            city=city,
            total_price=total_price,
            status='pending'
        )
        
        # Create order items
        for item in order_items:
            product = Product.objects.get(id=item['id'])
            OrderItem.objects.create(
                order=order,
                product=product,
                price=float(item['price']),
                quantity=int(item['quantity'])
            )
        
        # Send notification to Telegram
        from .telegram_bot import send_order_notification
        send_order_notification(order)
        
        # Redirect to confirmation page
        return redirect('order_confirmation')
    
    else:
        # Display the order form (same code as order_view)
        initial_data = {}
        if request.user.is_authenticated:
            if hasattr(request.user, 'email'):
                initial_data['email'] = request.user.email
            if hasattr(request.user, 'first_name') and hasattr(request.user, 'last_name'):
                initial_data['full_name'] = f"{request.user.first_name} {request.user.last_name}".strip()
        
        context = {
            'initial_data': initial_data
        }
        
        return render(request, 'store/order.html', context)

def category_products(request, slug):
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category, available=True)
    
    context = {
        'category': category,
        'products': products,
    }
    return render(request, 'store/category_products.html', context)

def search_products(request):
    query = request.GET.get('q', '')
    products = []
    
    if query:
        products = Product.objects.filter(
            Q(name__icontains=query) | 
            Q(description__icontains=query) |
            Q(category__name__icontains=query)
        ).distinct()
    
    context = {
        'query': query,
        'products': products,
    }
    return render(request, 'store/search.html', context)

@login_required
def cart_view(request):
    # This would normally use a cart session or database model
    # For simplicity, we'll just render the template
    return render(request, 'store/cart.html')

@login_required
def checkout(request):
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            
            # Get cart data from the hidden field
            import json
            cart_items = json.loads(request.POST.get('order_items', '[]'))
            total_price = 0
            
            # Calculate total price
            for item in cart_items:
                total_price += float(item['price']) * int(item['quantity'])
            
            # Add shipping if total is less than $50
            if total_price < 50:
                total_price += 5
                
            order.total_price = total_price
            order.save()
            
            # Create order items
            for item in cart_items:
                product = Product.objects.get(id=item['id'])
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    price=item['price'],
                    quantity=item['quantity']
                )
            
            messages.success(request, 'Your order has been placed successfully!')
            return redirect('order_confirmation')
    else:
        form = OrderForm()
    
    context = {
        'form': form,
    }
    return render(request, 'store/checkout.html', context)

@login_required
def add_review(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.user = request.user
            review.save()
            
            messages.success(request, 'Your review has been added successfully!')
            return redirect('product_detail', slug=product.slug)
    
    return redirect('product_detail', slug=product.slug)

def order_confirmation(request):
    # Get the latest order for this user
    if request.user.is_authenticated:
        try:
            latest_order = Order.objects.filter(user=request.user).latest('created')
            
            # Try to send notification if it wasn't sent before
            from .telegram_bot import send_order_notification
            send_order_notification(latest_order)
            
            # Calculate delivery date (2 days from now)
            from datetime import datetime, timedelta
            today = datetime.now()
            delivery_date = today + timedelta(days=2)
            formatted_delivery_date = delivery_date.strftime("%B %d, %Y")
            
            context = {
                'order': latest_order,
                'delivery_date': formatted_delivery_date
            }
            
            return render(request, 'store/order_confirmation.html', context)
        except Order.DoesNotExist:
            pass
    
    # If no order found or user not authenticated
    from datetime import datetime, timedelta
    today = datetime.now()
    delivery_date = today + timedelta(days=2)
    formatted_delivery_date = delivery_date.strftime("%B %d, %Y")
    
    context = {
        'delivery_date': formatted_delivery_date
    }
    
    return render(request, 'store/order_confirmation.html', context)

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=password)
            login(request, user)
            return redirect('index')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def place_order(request):
    if request.method == 'POST':
        # Get form data
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        city = request.POST.get('city')
        
        # Get cart data from hidden field
        import json
        order_items_json = request.POST.get('order_items_json', '[]')
        order_items = json.loads(order_items_json)
        
        # Get total from hidden field
        # Calculate shipping (free over $50, otherwise $0.99)
        subtotal = float(request.POST.get('subtotal', 0))
        shipping = 0 if subtotal > 50 else 0.99
        total_price = subtotal + shipping
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            full_name=full_name,
            email=email,
            phone=phone,
            address=address,
            city=city,
            total_price=total_price,
            status='pending'
        )
        
        # Create order items
        for item in order_items:
            product = Product.objects.get(id=item['id'])
            OrderItem.objects.create(
                order=order,
                product=product,
                price=float(item['price']),
                quantity=int(item['quantity'])
            )
        
        # Send notification to Telegram - Make sure this line is here!
        from .telegram_bot import send_order_notification
        send_order_notification(order)
        
        # Redirect to confirmation page
        return redirect('order_confirmation')
    
    return render(request, 'store/order.html')

@login_required
def buy_now(request, product_id):
    if request.method == 'POST':
        # Get product
        product = get_object_or_404(Product, id=product_id)
        quantity = int(request.POST.get('quantity', 1))
        
        # Get form data
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        city = request.POST.get('city')
        
        # Calculate total
        total_price = product.price * quantity
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            full_name=full_name,
            email=email,
            phone=phone,
            address=address,
            city=city,
            total_price=total_price,
            status='pending'
        )
        
        # Create order item
        OrderItem.objects.create(
            order=order,
            product=product,
            price=product.price,
            quantity=quantity
        )
        
        # Send notification to Telegram
        from .telegram_bot import send_order_notification
        send_order_notification(order)
        
        # Redirect to confirmation page
        return redirect('order_confirmation')
    
    # If not POST, redirect to product detail
    return redirect('product_detail', product_id=product_id)

@login_required
def profile(request):
    """
    Display user profile with order history and reviews
    """
    # Get user's orders
    orders = Order.objects.filter(user=request.user).order_by('-created')
    
    # Get user's reviews
    reviews = Review.objects.filter(user=request.user).order_by('-created')
    
    # Get user's liked products
    liked_products = Product.objects.filter(likes__user=request.user).order_by('-likes__created')
    
    context = {
        'orders': orders,
        'reviews': reviews,
        'liked_products': liked_products,
    }
    
    return render(request, 'store/profile.html', context)

@csrf_exempt
@login_required
def toggle_like(request, product_id):
    """
    Toggle like/unlike for a product
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST requests are allowed'}, status=405)
    
    product = get_object_or_404(Product, id=product_id)
    
    # Check if the user already liked this product
    like_exists = ProductLike.objects.filter(user=request.user, product=product).exists()
    
    if like_exists:
        # Unlike the product
        ProductLike.objects.filter(user=request.user, product=product).delete()
        liked = False
    else:
        # Like the product
        ProductLike.objects.create(user=request.user, product=product)
        liked = True
    
    # Return JSON response
    return JsonResponse({
        'liked': liked,
        'count': product.like_count()
    })

def debug_likes(request):
    """Debug view to check if likes are working"""
    products = Product.objects.all()[:5]
    likes = []
    
    for product in products:
        likes.append({
            'product_id': product.id,
            'product_name': product.name,
            'is_liked': product.is_liked_by(request.user) if request.user.is_authenticated else False,
            'like_count': product.like_count()
        })
    
    return JsonResponse({
        'user': request.user.username if request.user.is_authenticated else 'Anonymous',
        'likes': likes
    })

def test_likes(request):
    """Test page for likes functionality"""
    products = Product.objects.all()[:10]
    return render(request, 'store/test_likes.html', {'products': products})

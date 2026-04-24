# views.py
import razorpay
import json
import hmac
import hashlib
import random

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.mail import send_mail
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings

from .models import Product, Cart, user, wishlist, user_review, category, Order


# ─────────────────────────────────────────────
#  Razorpay client
# ─────────────────────────────────────────────
razorpay_client = razorpay.Client(
    auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
)


# ─────────────────────────────────────────────
#  Static pages
# ─────────────────────────────────────────────
def index(request):
    categories = category.objects.all()
    # Get products per category for tabs
    cat_products = {}
    for cat in categories:
        cat_products[cat.name] = Product.objects.filter(category=cat, available=True)[:8]
    
    all_products = Product.objects.filter(available=True).order_by('-id')[:8]
    
    cart_count = 0
    if 'name' in request.session:
        cart_count = Cart.objects.filter(user__name=request.session['name'], order_status=False).count()
    
    # Wishlist count
    wid_count = 0
    if 'name' in request.session:
        wid_count = wishlist.objects.filter(user__name=request.session['name']).count()
        
    context = {
        'categories': categories,
        'cat_products': cat_products,
        'all_products': all_products,
        'cart_count': cart_count,
        'wid_count': wid_count,
    }
    return render(request, 'index.html', context)


def about(request):
    return render(request, 'about.html')


def contact(request):
    return render(request, 'contact.html')


def testimonial(request):
    return render(request, 'testimonial.html')


def order_detail(request):
    return render(request, 'order_detail.html')


# ─────────────────────────────────────────────
#  Shop
# ─────────────────────────────────────────────
def shop(request):
    query = request.GET.get('q')
    cat_id = request.GET.get('category')
    sort = request.GET.get('sort')
    
    products = Product.objects.filter(available=True)
    
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )
    
    if cat_id:
        products = products.filter(category_id=cat_id)
        
    if sort == 'price_low':
        products = products.order_by('price')
    elif sort == 'price_high':
        products = products.order_by('-price')
    else:
        products = products.order_by('-id')
        
    # Pagination
    paginator = Paginator(products, 9) # 9 products per page
    page_number = request.GET.get('page')
    try:
        page_obj = paginator.get_page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)
        
    categories = category.objects.all()
    
    # Cart & Wishlist counts
    cart_count = 0
    wid_count = 0
    if 'name' in request.session:
        cart_count = Cart.objects.filter(user__name=request.session['name'], order_status=False).count()
        wid_count = wishlist.objects.filter(user__name=request.session['name']).count()
        
    context = {
        'products': page_obj,
        'categories': categories,
        'query': query,
        'selected_category': int(cat_id) if cat_id else None,
        'selected_sort': sort,
        'cart_count': cart_count,
        'wid_count': wid_count,
        'all_products_count': Product.objects.filter(available=True).count(),
    }
    return render(request, 'shop.html', context)


def shop_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    reviews = user_review.objects.filter(Product=product).order_by('-created_at')
    
    # Related products (same category, excluding current)
    related_products = Product.objects.filter(category=product.category).exclude(id=product.id)[:10]
    
    # Categories for sidebar
    categories = category.objects.all()
    
    # Featured products (just some other products)
    featured_products = Product.objects.exclude(category=product.category)[:6]
    
    # Cart & Wishlist counts
    cart_count = 0
    wid_count = 0
    if 'name' in request.session:
        cart_count = Cart.objects.filter(user__name=request.session['name'], order_status=False).count()
        wid_count = wishlist.objects.filter(user__name=request.session['name']).count()
        
    context = {
        'product': product,
        'reviews': reviews,
        'related_products': related_products,
        'featured_products': featured_products,
        'categories': categories,
        'cart_count': cart_count,
        'wid_count': wid_count,
        'all_products_count': Product.objects.filter(available=True).count(),
    }
    return render(request, 'shop_detail.html', context)


def search_item(request):
    query = request.GET.get('q', '')
    return redirect(f'/shop/?q={query}')


# ─────────────────────────────────────────────
#  Auth
# ─────────────────────────────────────────────
def register(request):
    if request.POST:
        name = request.POST['name']
        email = request.POST['email']
        password1 = request.POST['password1']
        password2 = request.POST['password2']
        if user.objects.filter(name=name).exists():
            return render(request, 'register.html', {"msg": "Name already exists"})
        elif user.objects.filter(email=email).exists():
            return render(request, 'register.html', {"msg": "Email already registered"})
        else:
            if password1 == password2:
                user.objects.create(name=name, email=email, password=password1)
                return redirect('login')
            else:
                return render(request, 'register.html', {"msg": "Passwords do not match"})
    return render(request, 'register.html')


def login(request):
    if "name" in request.session:
        return redirect('index')
    if request.POST:
        name = request.POST['name']
        password = request.POST['password1']
        try:
            u = user.objects.get(name=name)
            if u.password == password:
                request.session["name"] = u.name
                return redirect('index')
            else:
                return render(request, "login.html", {"msg": "Incorrect password"})
        except user.DoesNotExist:
            return render(request, "login.html", {"msg": "User does not exist"})
    return render(request, "login.html")


def logout(request):
    if 'name' in request.session:
        del request.session['name']
    return redirect('login')


def profile(request):
    if 'name' not in request.session:
        return redirect('login')
    uid = user.objects.get(name=request.session['name'])
    if request.POST:
        uid.name = request.POST['name']
        uid.email = request.POST['email']
        uid.phone_number = request.POST['phone_number']
        if request.FILES.get('image'):
            uid.image = request.FILES['image']
        uid.save()
        request.session["name"] = uid.name
    return render(request, 'profile.html', {"uid": uid})


def f_password(request):
    if request.POST:
        email = request.POST['email']
        otp = random.randint(1000, 9999)
        try:
            uid = user.objects.get(email=email)
            send_mail(
                "Fruitables - Reset Password",
                f"Your OTP for password reset is: {otp}",
                "naman6865@gmail.com",
                [email]
            )
            uid.otp = otp
            uid.save()
            return render(request, 'confirm_password.html', {"uid": uid})
        except user.DoesNotExist:
            return render(request, 'f_password.html', {"msg": "Invalid Email"})
    return render(request, 'f_password.html')


def confirm_password(request):
    if request.method == 'POST':
        email = request.POST['email']
        otp = request.POST['otp']
        new_password = request.POST['new_password']
        confirm_pw = request.POST['confirm_password']
        try:
            uid = user.objects.get(email=email)
            if uid.otp == int(otp):
                if new_password == confirm_pw:
                    uid.password = new_password
                    uid.save()
                    return redirect('login')
                else:
                    return render(request, 'confirm_password.html', {"msg": "Passwords do not match", "uid": uid})
            else:
                return render(request, 'confirm_password.html', {"msg": "Invalid OTP", "uid": uid})
        except user.DoesNotExist:
            return render(request, 'confirm_password.html', {"msg": "User not found"})
    return render(request, "confirm_password.html")


# ─────────────────────────────────────────────
#  Cart
# ─────────────────────────────────────────────
def add_to_cart(request, id):
    if 'name' not in request.session:
        return redirect('login')
    uid = user.objects.get(name=request.session['name'])
    pid = get_object_or_404(Product, id=id)
    existing = Cart.objects.filter(user=uid, Product=pid, order_status=False).first()
    if existing:
        existing.quantity += 1
        existing.total_price = existing.quantity * pid.price
        existing.save()
    else:
        Cart.objects.create(user=uid, Product=pid, quantity=1, total_price=pid.price)
    return redirect('cart')


def cart_plus(request, id):
    cid = get_object_or_404(Cart, id=id)
    cid.quantity += 1
    cid.total_price = cid.Product.price * cid.quantity
    cid.save()
    return redirect('cart')


def cart_minus(request, id):
    cid = get_object_or_404(Cart, id=id)
    if cid.quantity > 1:
        cid.quantity -= 1
        cid.total_price = cid.quantity * cid.Product.price
        cid.save()
    else:
        cid.delete()
    return redirect('cart')


def delete_cart(request, id):
    cart_item = get_object_or_404(Cart, id=id)
    cart_item.delete()
    return redirect('cart')


def cart(request):
    if 'name' not in request.session:
        return redirect('login')

    user_name = request.session['name']
    cart_items = Cart.objects.filter(user__name=user_name, order_status=False).order_by('-added_at')

    paginator = Paginator(cart_items, 5)
    page = request.GET.get('page')
    try:
        page_cart = paginator.page(page)
    except PageNotAnInteger:
        page_cart = paginator.page(1)
    except EmptyPage:
        page_cart = paginator.page(paginator.num_pages)

    subtotal = sum(item.total_price for item in cart_items)
    shipping = 3
    total = subtotal + shipping

    total_pages = paginator.num_pages
    current_page = page_cart.number
    if total_pages <= 5:
        page_range = range(1, total_pages + 1)
    else:
        start_page = max(current_page - 2, 1)
        end_page = min(current_page + 2, total_pages)
        page_range = range(start_page, end_page + 1)

    return render(request, 'cart.html', {
        'cid': page_cart,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total,
        'page_range': page_range,
        'current_page': current_page,
        'total_pages': total_pages,
        'cart_count': cart_items.count(),
    })


# ─────────────────────────────────────────────
#  Checkout with Razorpay
# ─────────────────────────────────────────────
def chackout(request):
    if 'name' not in request.session:
        return redirect('login')

    uid = user.objects.get(name=request.session['name'])
    cart_items = Cart.objects.filter(user=uid, order_status=False).select_related('Product')

    if not cart_items.exists():
        messages.warning(request, "Your cart is empty. Please add items before checkout.")
        return redirect('cart')

    subtotal = sum(item.total_price for item in cart_items)
    shipping = 3
    total = float(subtotal) + shipping
    # Razorpay amount is in paise (multiply by 100)
    amount_paise = int(total * 100)

    razorpay_order = None
    razorpay_order_id = None

    try:
        # Debug: Total and Paisa
        print(f"[DEBUG] Checkout Total: {total}, Amount Paise: {amount_paise}")
        
        razorpay_order = razorpay_client.order.create({
            "amount": amount_paise,
            "currency": "INR",
            "payment_capture": 1,
        })
        razorpay_order_id = razorpay_order['id']
        print(f"[DEBUG] Generated Razorpay Order ID: {razorpay_order_id}")
    except Exception as e:
        print(f"[ERROR] Razorpay order creation failed: {str(e)}")
        messages.error(request, f"Payment gateway error: {str(e)}")

    context = {
        'uid': uid,
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total,
        'razorpay_order_id': razorpay_order_id,
        'razorpay_key_id': settings.RAZORPAY_KEY_ID,
        'amount_paise': amount_paise,
        'cart_count': cart_items.count(),
    }
    return render(request, 'chackout.html', context)


@csrf_exempt
def razorpay_callback(request):
    """Called by Razorpay after payment. Verifies signature and marks order paid."""
    if request.method == 'POST':
        payment_id = request.POST.get('razorpay_payment_id', '')
        razorpay_order_id = request.POST.get('razorpay_order_id', '')
        signature = request.POST.get('razorpay_signature', '')
        billing_first_name = request.POST.get('billing_first_name', '')
        billing_last_name = request.POST.get('billing_last_name', '')
        billing_email = request.POST.get('billing_email', '')
        billing_phone = request.POST.get('billing_phone', '')
        billing_address = request.POST.get('billing_address', '')
        billing_city = request.POST.get('billing_city', '')
        billing_country = request.POST.get('billing_country', '')
        billing_pincode = request.POST.get('billing_pincode', '')

        # Verify signature
        generated_signature = hmac.new(
            key=settings.RAZORPAY_KEY_SECRET.encode(),
            msg=(razorpay_order_id + "|" + payment_id).encode(),
            digestmod=hashlib.sha256
        ).hexdigest()

        if 'name' not in request.session:
            return redirect('login')

        uid = user.objects.get(name=request.session['name'])
        cart_items = Cart.objects.filter(user=uid, order_status=False)
        subtotal = sum(item.total_price for item in cart_items)
        total = float(subtotal) + 3  # shipping

        if generated_signature == signature:
            # Payment verified – create order record
            order = Order.objects.create(
                user=uid,
                razorpay_order_id=razorpay_order_id,
                razorpay_payment_id=payment_id,
                razorpay_signature=signature,
                amount=total,
                status='paid',
                first_name=billing_first_name,
                last_name=billing_last_name,
                email=billing_email,
                phone=billing_phone,
                address=billing_address,
                city=billing_city,
                country=billing_country,
                pincode=billing_pincode,
            )
            # Mark cart items as ordered
            cart_items.update(order_status=True)
            messages.success(request, f"🎉 Payment successful! Order #{order.id} confirmed.")
            return redirect('payment_success', order_id=order.id)
        else:
            messages.error(request, "Payment verification failed. Please contact support.")
            return render(request, 'payment_failed.html', {'razorpay_order_id': razorpay_order_id})

    return redirect('chackout')


@csrf_exempt
def razorpay_cod(request):
    """Handle Cash on Delivery order placement."""
    if request.method == 'POST':
        if 'name' not in request.session:
            return redirect('login')

        uid = user.objects.get(name=request.session['name'])
        cart_items = Cart.objects.filter(user=uid, order_status=False)

        if not cart_items.exists():
            messages.warning(request, "Your cart is empty.")
            return redirect('cart')

        subtotal = sum(item.total_price for item in cart_items)
        total = float(subtotal) + 3  # shipping

        order = Order.objects.create(
            user=uid,
            amount=total,
            status='cod',
            first_name=request.POST.get('billing_first_name', ''),
            last_name=request.POST.get('billing_last_name', ''),
            email=request.POST.get('billing_email', ''),
            phone=request.POST.get('billing_phone', ''),
            address=request.POST.get('billing_address', ''),
            city=request.POST.get('billing_city', ''),
            country=request.POST.get('billing_country', ''),
            pincode=request.POST.get('billing_pincode', ''),
        )
        cart_items.update(order_status=True)
        messages.success(request, f"✅ Order #{order.id} placed! Pay on delivery.")
        return redirect('payment_success', order_id=order.id)

    return redirect('chackout')


def payment_success_view(request, order_id):
    """Display the success page for a specific order."""
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'payment_success.html', {'order': order})


# ─────────────────────────────────────────────
#  Wishlist
# ─────────────────────────────────────────────
def add_wishlist(request, id):
    if 'name' not in request.session:
        return redirect('login')
    uid = user.objects.get(name=request.session['name'])
    pid = get_object_or_404(Product, id=id)
    existing = wishlist.objects.filter(user=uid, product=pid)
    if existing.exists():
        existing.delete()
    else:
        wishlist.objects.create(user=uid, product=pid)
    referer = request.META.get('HTTP_REFERER', '')
    if 'wishlist' in referer:
        return redirect('wishlists')
    return redirect('shop')


def wishlists(request):
    if 'name' not in request.session:
        return redirect('login')
    uid = user.objects.get(name=request.session['name'])
    wishlist_items = wishlist.objects.filter(user=uid).select_related('product')
    shop_items = Cart.objects.filter(user=uid, order_status=False).select_related('Product')
    sub_total = sum(i.total_price for i in shop_items)
    shipping = 0 if sub_total == 0 or sub_total > 99 else 20
    total = sub_total + shipping
    context = {
        "uid": uid,
        "wid_count": wishlist.objects.filter(user=uid).count(),
        "cid_count": shop_items.count(),
        "wishlist_items": wishlist_items,
        "shop_items": shop_items,
        "sub_total": sub_total,
        "shipping": shipping,
        "total": total,
    }
    return render(request, "wishlist1.html", context)


def remove_wishlist(request, id):
    wishlist_item = get_object_or_404(wishlist, id=id)
    wishlist_item.delete()
    return redirect('wishlists')


# ─────────────────────────────────────────────
#  Reviews
# ─────────────────────────────────────────────
def add_user_review(request, product_id):
    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        review = request.POST.get('review')
        rating = request.POST.get('rating')
        if not all([name, email, review, rating]):
            messages.error(request, "All fields are required.")
            return redirect('shop_detail', product_id=product_id)
        product = get_object_or_404(Product, id=product_id)
        user_review.objects.create(name=name, email=email, Product=product, review=review, rating=rating)
        messages.success(request, "Your review has been submitted.")
    return redirect('shop_detail', product_id=product_id)

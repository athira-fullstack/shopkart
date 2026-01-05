from .models import CartItem, Order
import json
from .models import Category, Product
from django.shortcuts import redirect, render, get_object_or_404
from . models import *
import random  # used for random offer percentages
from django.contrib.auth.models import User
from .models import UserProfile
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse
import time
from django.utils import timezone
import urllib.parse  # for safe URL encoding
from .product_details_data import PRODUCT_DETAILS
import datetime
import random
import re
from django.template import TemplateDoesNotExist
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import Product, Wishlist
from django.views.decorators.http import require_POST


# Create your views here.


from django.db.models import Q
from random import sample


def home(request):
    # Fetch only active categories
    categories = Category.objects.filter(status=False)

    # Get some special product groups
    trending_products = Product.objects.filter(trending=True, status=False)[:12]
    latest_products = Product.objects.filter(status=False).order_by('-created_at')[:12]
    top_deals = Product.objects.filter(status=False).order_by('?')[:12]  # random deals
    home_essentials = Product.objects.filter(category__name__icontains='Home', status=False)[:12]
    appliances = Product.objects.filter(category__name__icontains='Appliance', status=False)[:12]

    # Combine all sections into one context dictionary
    context = {
        'categories': categories,
        'trending_products': trending_products,
        'latest_products': latest_products,
        'top_deals': top_deals,
        'home_essentials': home_essentials,
        'appliances': appliances,
    }

    return render(request, 'shop/home.html', context)


def category_products(request, category_name):
    # Find the category instance based on the name
    category = get_object_or_404(Category, name__iexact=category_name)

    # All products that belong to this category
    products_all = Product.objects.filter(category=category, status=False)

    # Brand-specific (for Mobiles only)
    iqoo_products = Product.objects.filter(
        vendor__iexact='iQOO', category=category, status=False)
    samsung_products = Product.objects.filter(
        vendor__iexact='Samsung', category=category, status=False)

    # For Mobiles: exclude iQOO and Samsung from lower grid
    if category.name.lower() == 'mobiles':
        other_products = products_all.exclude(
            vendor__iexact='iQOO').exclude(vendor__iexact='Samsung')
    else:
        other_products = products_all

    # -----------------------------
    # Add random offer percentage for Fashion category
    # -----------------------------
    if category.name.lower() == 'fashion':
        for product in other_products:
            # 50% chance to show an offer
            if random.choice([True, False]):
                product.offer_percent = random.randint(10, 50)  # 10–50% OFF
            else:
                product.offer_percent = None
    else:
        for product in other_products:
            product.offer_percent = None
    # -----------------------------
    if category.name.lower() == 'books':
        for product in other_products:
            # 50% chance to show limited deal
            product.limited_deal = random.choice([True, False])
    else:
        for product in other_products:
            product.limited_deal = False

    context = {
        'category': category,
        'iqoo_products': iqoo_products,
        'samsung_products': samsung_products,
        'other_products': other_products,
    }

    return render(request, 'shop/CategoryMobiles.html', context)


# ----------------------------
# Login - enter email or phone
# ----------------------------
def login_view(request):
    if request.method == "POST":
        contact = request.POST.get("contact", "").strip()
        if not contact:
            messages.error(
                request, "Please enter your email or mobile number.")
            return redirect("login")

        request.session["contact_value"] = contact

        if contact.isdigit():
            if UserProfile.objects.filter(phone=contact).exists():
                return redirect("password_login")
            else:
                return redirect("new_user")
        else:
            if User.objects.filter(email=contact).exists():
                return redirect("password_login")
            else:
                return redirect("new_user")

    return render(request, "shop/login.html")

# ----------------------------
# New user intermediate page
# ----------------------------


def new_user(request):
    contact = request.session.get("contact_value")
    if not contact:
        return redirect("login")

    contact_type = "email" if "@" in contact else "mobile"
    return render(request, "shop/new_user.html", {
        "contact": contact,
        "contact_type": contact_type
    })

# ----------------------------
# Password login
# ----------------------------


def password_login(request):
    contact = request.session.get("contact_value")
    if not contact:
        return redirect("login")

    if request.method == "POST":
        password = request.POST.get("password").strip()
        user = None

        if contact.isdigit():  # phone login
            try:
                profile = UserProfile.objects.get(phone=contact)
                user = profile.user
            except UserProfile.DoesNotExist:
                user = None
        else:  # email login
            try:
                user = User.objects.get(email=contact)
            except User.DoesNotExist:
                user = None

        if user:
            user = authenticate(username=user.username, password=password)
            if user:
                login(request, user)
                messages.success(request, f"Welcome back, {user.username}!")
                request.session.pop("contact_value", None)
                return redirect("home")
            else:
                messages.error(request, "Invalid password. Please try again.")
        else:
            messages.error(request, "No account found. Please signup first.")

    return render(request, "shop/password_login.html", {"contact": contact})

# ----------------------------
# Forgot Password View
# ----------------------------


def forgot_password(request):
    # prefill if coming from login
    contact = request.session.get("contact_value", "")

    if request.method == "POST":
        contact_input = request.POST.get("contact", "").strip()

        if not contact_input:
            messages.error(
                request, "Please enter your email or mobile number.")
            return redirect("forgot_password")

        # Check if user exists
        user = None
        if contact_input.isdigit():  # phone login
            try:
                profile = UserProfile.objects.get(phone=contact_input)
                user = profile.user
            except UserProfile.DoesNotExist:
                user = None
        else:  # email login
            try:
                user = User.objects.get(email=contact_input)
            except User.DoesNotExist:
                user = None

        # Save contact in session for the next reset page
        request.session["reset_contact"] = contact_input

        # Show neutral message (even if user doesn't exist)
        messages.success(
            request,
            f"If an account exists with {contact_input}, password reset instructions have been sent."
        )

        return redirect("password_reset")  # redirect to password reset page

    return render(request, "shop/forgot_password.html", {"contact": contact})


def password_reset(request):
    contact_input = request.session.get("reset_contact", "")

    if not contact_input:
        return redirect("forgot_password")  # if no session, redirect back

    if request.method == "POST":
        new_password = request.POST.get("password", "").strip()
        confirm_password = request.POST.get("confirm_password", "").strip()

        if len(new_password) < 6:
            messages.error(request, "Password must be at least 6 characters.")
            return redirect("password_reset")

        if new_password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect("password_reset")

        # Find the user
        user = None
        if contact_input.isdigit():
            try:
                profile = UserProfile.objects.get(phone=contact_input)
                user = profile.user
            except UserProfile.DoesNotExist:
                user = None
        else:
            try:
                user = User.objects.get(email=contact_input)
            except User.DoesNotExist:
                user = None

        if user:
            user.set_password(new_password)
            user.save()
            messages.success(
                request, "Your password has been updated successfully!")
            request.session.pop("reset_contact", None)  # clear session
            return redirect("login")
        else:
            messages.error(request, "User not found. Please try again.")
            return redirect("forgot_password")

    return render(request, "shop/reset_password.html", {"contact": contact_input})

# Signup / Register new users
# ----------------------------


def signup(request):
    contact = request.session.get("contact_value")
    if not contact:
        return redirect("login")

    if request.method == "POST":
        username = request.POST.get("name").strip()
        password = request.POST.get("password").strip()

        if len(password) < 6:
            messages.error(
                request, "Password must be at least 6 characters long.")
            return redirect("signup")

        # Check if user already exists
        if contact.isdigit():
            if UserProfile.objects.filter(phone=contact).exists():
                messages.info(request, "Account already exists. Please login.")
                return redirect("password_login")
        else:
            if User.objects.filter(email=contact).exists():
                messages.info(request, "Account already exists. Please login.")
                return redirect("password_login")

        # Create user
        user = User.objects.create_user(
            username=username,
            password=password,
            email=contact if "@" in contact else ""
        )
        user.first_name = username
        user.save()

        # Store phone if input is number
        if contact.isdigit():
            user.userprofile.phone = contact
            user.userprofile.save()

        login(request, user)
        messages.success(
            request, f"Account created successfully! Welcome, {username}!")
        request.session.pop("contact_value", None)
        return redirect("home")

    return render(request, "shop/register.html", {"contact": contact})

# ----------------------------
# Logout
# ----------------------------


def logout_view(request):
    # ✅ Clear all old messages before adding a new one
    list(messages.get_messages(request))

    # ✅ Perform logout
    logout(request)

    # ✅ Add only the fresh logout message
    messages.success(request, "You have been logged out successfully.")

    # ✅ Redirect to login or home
    return redirect('login')  # or 'home' — whichever you want


def product_detail(request, product_id):
    # Fetch product safely
    product = get_object_or_404(Product, id=product_id)
    category = product.category
    category_name = category.name.lower().strip()

    # --------------------------
    # Delivery date
    # --------------------------
    today = datetime.date.today()
    delivery_days = random.randint(2, 5)
    delivery_date = (
        today + datetime.timedelta(days=delivery_days)).strftime("%a, %d %b")

    # --------------------------
    # Ratings / Offers (dummy for now)
    # --------------------------
    rating = round(random.uniform(3.5, 5.0), 1)
    review_count = random.randint(100, 10000)
    review_number = random.randint(10, 1000)
    offer_percent = random.randint(5, 50)
    original_price = product.selling_price + random.randint(500, 3000)

    # --------------------------
    # Category-specific highlights / specs
    # --------------------------
    highlights = []
    specs = {}
    sellers = []
    detailed_description = {}

    # --------------------------
    # Check wishlist for logged-in user
    # --------------------------
    is_in_wishlist = False
    if request.user.is_authenticated:
        is_in_wishlist = Wishlist.objects.filter(
            user=request.user, product=product).exists()

    # ============================================================== #
    # MOBILES CATEGORY (unchanged)
    # ============================================================== #
    if category_name == 'mobiles':
        highlights = random.sample([
            "6.67-inch AMOLED Display",
            "50MP Rear + 16MP Front Camera",
            "6000mAh Battery with Fast Charging",
            "Dimensity 920 5G Processor",
            "120Hz Refresh Rate",
            "Corning Gorilla Glass 5 Protection"
        ], 4)

        specs = {
            "Display": "6.67-inch FHD+ AMOLED (120Hz)",
            "Camera": "50MP + 16MP Front",
            "Memory": "8GB / 128GB",
            "Battery": "6000mAh with 44W Fast Charge",
            "Processor": "Dimensity 920 5G",
        }

        sellers = ["SmartMobiles", "TechWorld", "EcomDealer"]

        # Use product data if available
        brand = getattr(product, "brand", None) or getattr(
            product, "vendor", None) or "Unknown Brand"
        product_name = (product.name or "").strip()
        model_name = getattr(product, "model_name", None)
        model_number = getattr(product, "model_number", None)
        color = getattr(product, "color", None) or "Black"
        internal_storage = getattr(
            product, "internal_storage", None) or "128GB"
        ram = getattr(product, "ram", None) or "8GB"
        battery_capacity = getattr(
            product, "battery_capacity", None) or "6000mAh"

        if not model_name:
            if brand and product_name.lower().startswith(brand.lower()):
                model_name = product_name[len(brand):].strip() or product_name
            else:
                model_name = product_name or "Model"

        if not model_number:
            model_number = f"{brand[:3].upper()}-{product.id}"

        detailed_description = {
            "overview": (
                f"Experience next-level performance with the {brand} {model_name}. "
                f"Featuring a stunning display, fast processor, and long-lasting {battery_capacity} battery, "
                "this smartphone is built to handle gaming, streaming, and multitasking effortlessly."
            ),
            "extra_features": [
                f"{battery_capacity} battery with fast charging.",
                "IP69-rated water and dust resistance for extra durability.",
                f"Smooth performance powered by {ram} RAM and {internal_storage} storage."
            ],
            "technical_sections": {
                "General": {
                    "In The Box": getattr(product, "in_the_box", "Handset, Charger, USB Cable, SIM Ejector Tool, User Manual"),
                    "Brand": brand,
                    "Model Name": model_name,
                    "Model Number": model_number,
                    "Color": color,
                    "SIM Type": getattr(product, "sim_type", "Dual SIM (Nano + Nano)"),
                    "Touchscreen": getattr(product, "touchscreen", "Yes"),
                },
                "Display Features": {
                    "Display Size": getattr(product, "display_size", "6.67 inch"),
                    "Resolution Type": getattr(product, "resolution_type", "FHD+"),
                    "Display Type": getattr(product, "display_type", "AMOLED"),
                    "Other Display Features": getattr(product, "display_extra", "120Hz Refresh Rate, HDR10+ Support"),
                },
                "OS & Processor Features": {
                    "Operating System": getattr(product, "operating_system", "Android 14"),
                    "Processor Type": getattr(product, "processor_type", "MediaTek Dimensity 920"),
                    "Processor Core": getattr(product, "processor_core", "Octa Core"),
                    "Primary Clock Speed": getattr(product, "primary_clock_speed", "2.5 GHz"),
                },
                "Memory & Storage Features": {
                    "Internal Storage": internal_storage,
                    "RAM": ram,
                    "Expandable Storage": getattr(product, "expandable_storage", "Up to 1TB"),
                },
                "Camera Features": {
                    "Primary Camera": getattr(product, "primary_camera", "50MP"),
                    "Secondary Camera": getattr(product, "secondary_camera", "16MP Front"),
                    "Video Recording": getattr(product, "video_recording", "4K @30fps"),
                },
                "Connectivity Features": {
                    "Network Type": getattr(product, "network_type", "5G, 4G, 3G, 2G"),
                    "Wi-Fi Version": getattr(product, "wifi_version", "Wi-Fi 6"),
                    "Bluetooth": getattr(product, "bluetooth", "v5.2"),
                    "NFC": getattr(product, "nfc", "Yes"),
                    "USB Connectivity": getattr(product, "usb_connectivity", "Type-C"),
                },
                "Battery & Power Features": {
                    "Battery Capacity": battery_capacity,
                    "Battery Type": getattr(product, "battery_type", "Li-Polymer"),
                    "Charging": getattr(product, "charging", "44W Fast Charging"),
                },
                "Dimensions": {
                    "Width": getattr(product, "width", "75.3 mm"),
                    "Height": getattr(product, "height", "164.2 mm"),
                    "Depth": getattr(product, "depth", "8.3 mm"),
                    "Weight": getattr(product, "weight", "185 g"),
                },
                "Warranty": {
                    "Warranty Summary": getattr(product, "warranty_summary", "1 Year Manufacturer Warranty"),
                    "Domestic Warranty": getattr(product, "domestic_warranty", "1 Year"),
                }
            }
        }

    # ============================================================== #
    # FASHION (unchanged)
    # ============================================================== #
    elif category_name == 'fashion':
        highlights = [
            "Premium soft silk fabric",
            "Elegant traditional design",
            "Lightweight and comfortable",
        ]
        specs = {
            "Material": "Soft Silk",
            "Color": "Red",
            "Size": "Free / S / M / L",
            "Blouse Piece": "Included",
        }
        sellers = ["StyleHub", "TrendyFabrics", "ElegantWear"]

    # ============================================================== #
    # BOOKS (unchanged)
    # ============================================================== #
    elif category_name == 'books':
        highlights = [
            "Comprehensive syllabus coverage",
            "Includes previous year questions",
            "Updated edition for current exams",
        ]
        specs = {
            "Author": "Rajpal Singh",
            "Pages": "650",
            "Language": "Hindi",
            "Edition": "6th Edition",
        }
        sellers = ["BookWorld", "ReadersPoint", "EduMart"]

    # ============================================================== #
    # HOME & KITCHEN / HOME APPLIANCES (UPDATED ✅)
    # ============================================================== #
    elif category_name in ['home', 'home & kitchen', 'home and kitchen', 'home & appliances']:
        highlights = [
            "Energy-efficient cooling system",
            "Durable steel body",
            "LED temperature display",
        ]
        specs = {
            "Brand": getattr(product, "brand", "Whirlpool"),
            "Type": getattr(product, "type", "Washing Machine"),
            "Capacity": getattr(product, "capacity", "7 Kg"),
            "Color": getattr(product, "color", "Silver"),
            "Star Rating": getattr(product, "energy_rating", "5 Star"),
            "Warranty": getattr(product, "warranty", "2 Years Comprehensive Warranty"),
        }
        sellers = ["HomeEssentials", "ApplianceWorld", "KitchenKing"]

        detailed_description = {
            "overview": (
                f"Keep your clothes fresh and clean with the {specs['Brand']} {specs['Type']}. "
                f"Equipped with a powerful motor and {specs['Star Rating']} energy efficiency, "
                "this appliance offers a perfect combination of performance and savings."
            ),
            "extra_features": [
                "Air Dry and Spin Dry options for faster drying.",
                "Rust-free body for long-lasting durability.",
                "Auto Balance System for reduced vibration and noise.",
            ],
            "technical_sections": {
                "General": {
                    "Brand": specs["Brand"],
                    "Type": specs["Type"],
                    "Capacity": specs["Capacity"],
                    "Color": specs["Color"],
                    "Energy Rating": specs["Star Rating"],
                },
                "Performance Features": {
                    "Motor Type": getattr(product, "motor_type", "Inverter Motor"),
                    "Wash Programs": getattr(product, "wash_programs", "Quick Wash, Heavy Wash, Rinse+Spin"),
                    "Max Spin Speed": getattr(product, "max_spin_speed", "1200 RPM"),
                },
                "Body Features": {
                    "Body Material": getattr(product, "body_material", "Stainless Steel Drum"),
                    "Tub Material": getattr(product, "tub_material", "Polypropylene"),
                    "Lid Material": getattr(product, "lid_material", "Toughened Glass"),
                },
                "Convenience Features": {
                    "Child Lock": getattr(product, "child_lock", "Yes"),
                    "Digital Display": getattr(product, "digital_display", "Yes"),
                    "Memory Backup": getattr(product, "memory_backup", "Yes"),
                },
                "Power Features": {
                    "Power Consumption": getattr(product, "power_consumption", "230 W"),
                    "Power Requirement": getattr(product, "power_requirement", "AC 230V, 50Hz"),
                },
                "Warranty": {
                    "Warranty Summary": getattr(product, "warranty_summary", "2 Years Comprehensive Warranty"),
                    "Covered in Warranty": getattr(product, "covered_in_warranty", "All Manufacturing Defects"),
                    "Not Covered in Warranty": getattr(product, "not_covered_in_warranty", "Physical Damage, Corrosion"),
                },
            },
        }

    # ============================================================== #
    # ELECTRONICS (unchanged)
    # ============================================================== #
    elif category_name == 'electronics':
        highlights = [
            "Lightweight design",
            "Long battery life",
            "Ideal for students and professionals",
        ]
        specs = {
            "Processor": "Intel Celeron N4500",
            "RAM": "4GB",
            "Storage": "64GB eMMC",
            "Display": "11.6 inch HD",
            "OS": "Chrome OS",
        }
        sellers = ["ElectroShop", "GadgetStore", "DigitalDealers"]

    # ============================================================== #
    # OTHER CATEGORIES (unchanged)
    # ============================================================== #
    else:
        highlights = ["Feature-rich", "Good value for money"]
        specs = {"Note": "No category-specific specs available."}
        sellers = ["Shopkart Seller"]

    # --------------------------
    # Context for template
    # --------------------------
    context = {
        'product': product,
        'category': category,
        'is_in_wishlist': is_in_wishlist,
        'delivery_date': delivery_date,
        'rating': rating,
        'review_count': review_count,
        'review_number': review_number,
        'offer_percent': offer_percent,
        'original_price': original_price,
        'highlights': highlights,
        'specs': specs,
        'seller': random.choice(sellers),
        'long_description': product.description,
        'long_description_points': [
            "Feature point 1",
            "Feature point 2",
            "Feature point 3",
        ],
        'detailed_description': detailed_description,
    }

    # --------------------------
    # Template selection (auto)
    # --------------------------
    category_slug = category_name.replace('&', 'and').replace(' ', '_')

    template_candidates = [
        f"shop/product_detail_{category_slug}.html",
        "shop/product_detail_base.html",
        "shop/product_detail.html",
    ]

    for tpl in template_candidates:
        try:
            return render(request, tpl, context)
        except TemplateDoesNotExist:
            continue

    raise TemplateDoesNotExist(template_candidates)


@login_required
def toggle_wishlist(request):
    if request.method == "POST":
        product_id = request.POST.get("product_id")

        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return JsonResponse({"error": "Product not found"}, status=404)

        user = request.user
        wishlist_item = Wishlist.objects.filter(user=user, product=product)

        if wishlist_item.exists():
            wishlist_item.delete()
            return JsonResponse({"status": "removed"})
        else:
            Wishlist.objects.create(user=user, product=product)
            return JsonResponse({"status": "added"})

    return JsonResponse({"error": "Invalid request"}, status=400)


def wishlist_view(request):
    if not request.user.is_authenticated:
        return redirect("login")

    wishlist_items = Wishlist.objects.filter(
        user=request.user).select_related("product")

    # Calculate savings for each product
    for item in wishlist_items:
        item.savings = item.product.original_price - item.product.selling_price

    return render(request, "shop/wishlist.html", {"wishlist_items": wishlist_items})


def remove_from_wishlist(request):
    if request.method == "POST" and request.user.is_authenticated:
        data = json.loads(request.body)
        product_id = data.get("product_id")

        try:
            wishlist_item = Wishlist.objects.get(
                user=request.user, product_id=product_id)
            wishlist_item.delete()
            return JsonResponse({"success": True})
        except Wishlist.DoesNotExist:
            return JsonResponse({"success": False, "error": "Item not found"})
    return JsonResponse({"success": False, "error": "Invalid request"})


# shop/views.py


@login_required(login_url='login')
def add_to_cart(request, product_id):
    """Add a product to the user's cart or increase its quantity."""
    product = get_object_or_404(Product, id=product_id)

    # 1️⃣ Check stock availability
    if product.quantity <= 0:
        messages.warning(
            request, "Sorry, this product is currently out of stock.")
        return redirect('product_detail', product_id=product.id)

    # 2️⃣ Add or update cart item
    cart_item, created = CartItem.objects.get_or_create(
        user=request.user,
        product=product
    )

    # 3️⃣ Handle quantity limits
    if not created:
        if cart_item.quantity < product.quantity:
            cart_item.quantity += 1
            cart_item.save()
            messages.success(
                request, f"Added one more {product.name} to your cart.")
        else:
            messages.warning(
                request, "You’ve already added the maximum stock available.")
    else:
        messages.success(request, f"{product.name} added to your cart.")

    # ✅ Better UX: redirect to the cart page
    return redirect('product_detail', product_id=product.id)


@login_required
def cart_view(request):
    """Display all cart items for the logged-in user."""
    cart_items = CartItem.objects.filter(user=request.user)
    total_price = sum(item.total_price for item in cart_items)
    total_items = cart_items.count()

    # Detect if any item is out of stock (based on status=True)
    has_out_of_stock = any(item.product.status for item in cart_items)

    context = {
        "cart_items": cart_items,
        "total_price": total_price,
        "total_items": total_items,
        "has_out_of_stock": has_out_of_stock,  # ✅ new context key
    }
    return render(request, "shop/cart.html", context)


@login_required
def remove_from_cart(request, item_id):
    """Remove a product from the cart after confirmation."""
    cart_item = get_object_or_404(CartItem, id=item_id, user=request.user)
    cart_item.delete()
    messages.success(
        request, f"{cart_item.product.name} has been removed from your cart.")
    return redirect("cart_view")


@login_required
def update_cart_quantity(request, item_id):
    """Increase or decrease the quantity of an item in the cart."""
    cart_item = get_object_or_404(CartItem, id=item_id, user=request.user)

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "increase":
            cart_item.quantity += 1
            messages.success(
                request, f"Quantity of {cart_item.product.name} increased.")
        elif action == "decrease" and cart_item.quantity > 1:
            cart_item.quantity -= 1
            messages.info(
                request, f"Quantity of {cart_item.product.name} decreased.")
        else:
            messages.warning(request, "Quantity cannot be less than 1.")

        cart_item.save()

    return redirect('cart_view')

@login_required
def checkout(request):
    """Display checkout page and handle order placement."""
    cart_items = CartItem.objects.filter(user=request.user)
    total_price = sum(item.total_price for item in cart_items)

    if request.method == "POST":
        # 🧾 Create orders for all items in the cart
        if cart_items.exists():
            for item in cart_items:
                Order.objects.create(
                    user=request.user,
                    product=item.product,
                    quantity=item.quantity,
                    total_price=item.total_price,
                )

            # 🧹 Clear the cart after placing the order
            cart_items.delete()

            messages.success(request, "Your order has been placed successfully!")
            return redirect("order_success")
        else:
            messages.warning(request, "Your cart is empty. Add items before checkout.")
            return redirect("cart_view")

    context = {
        "cart_items": cart_items,
        "total_price": total_price,
    }
    return render(request, "shop/checkout.html", context)


@login_required
def checkout_success(request):
    """Display order success confirmation page."""
    return render(request, "shop/checkout_success.html")



@login_required
def place_order(request):
    if request.method == "POST":
        # In a real project, here you’d save the order
        messages.success(request, "Order placed successfully! 🎉")
        return redirect("home")


@login_required
def order_success(request):
    """Show success confirmation after placing an order."""
    return render(request, "shop/order_success.html")



@login_required
def orders(request):
    """Display all orders of the logged-in user."""
    user_orders = Order.objects.filter(user=request.user).order_by("-created_at")

    context = {
        "orders": user_orders,
    }
    return render(request, "shop/orders.html", context)

@login_required
def buy_now(request, product_id):
    """Handle Buy Now: Go directly to checkout for a single product."""
    product = get_object_or_404(Product, id=product_id)

    # Prepare temporary order preview
    temp_item = {
        "product": product,
        "quantity": 1,
        "total_price": product.selling_price,  # use selling_price if applicable
    }

    context = {
        "cart_items": [temp_item],   # show one product in checkout
        "total_price": product.selling_price,
        "is_buy_now": True,          # flag for template
    }

    return render(request, "shop/checkout.html", context)


@login_required
def place_buy_now_order(request):
    """Place a direct order for a single product."""
    if request.method == "POST":
        product_id = request.POST.get("product_id")
        product = get_object_or_404(Product, id=product_id)

        Order.objects.create(
            user=request.user,
            product=product,
            quantity=1,
            total_price=product.selling_price,
        )

        messages.success(request, "Your order has been placed successfully!")
        return redirect("order_success")  # or your success page name

    return redirect("home")


from django.db.models import Q
def search(request):
    query = request.GET.get("q", "").strip().lower()  # Convert to lowercase for uniform comparison
    products = []
    suggestions = []

    if query:
        # Replace hyphens and multiple spaces for flexible matching
        normalized_query = query.replace("-", " ").replace("_", " ")
        keywords = normalized_query.split()

        # Build a flexible search query
        q_objects = Q()
        for word in keywords:
            q_objects |= (
                Q(name__icontains=word) |
                Q(vendor__icontains=word) |
                Q(description__icontains=word) |
                Q(category__name__icontains=word)
            )

        products = Product.objects.filter(q_objects).order_by("-trending", "name").distinct()

    # If no results, show trending suggestions
    if not products.exists():
        suggestions = Product.objects.filter(trending=True)[:6]

    context = {
        "query": query,
        "products": products,
        "suggestions": suggestions,
    }
    return render(request, "shop/search_results.html", context)
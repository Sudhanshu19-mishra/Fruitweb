import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'newproject.settings')
django.setup()

from newapp.models import Product, category

def setup():
    # 1. Create Categories
    categories = ['Fruits', 'Vegetables', 'Meat', 'Bread']
    cat_objs = {}
    for name in categories:
        obj, created = category.objects.get_or_create(name=name)
        cat_objs[name] = obj
        if created:
            print(f"Created category: {name}")

    # 2. Assign existing products to categories
    # Products found: ['Mango', 'Banana', 'orange', 'straw berry', 'Fruits', 'Fruits', 'Apple']
    for p in Product.objects.all():
        name_lower = p.name.lower()
        if any(x in name_lower for x in ['mango', 'banana', 'orange', 'straw', 'apple', 'fruit']):
            p.category = cat_objs['Fruits']
        else:
            # Default to Fruits for now if unknown
            p.category = cat_objs['Fruits']
        p.save()
    print("Assigned existing products to 'Fruits' category.")

    # 3. Add products to empty categories (Vegetables, Meat, Bread)
    # We'll use placeholder images or existing ones if available
    # For now, we'll try to find an existing image to reuse
    sample_img = Product.objects.first().image if Product.objects.exists() else 'products/default.jpg'

    veggies = [
        ('Organic Tomato', 3.5, 'Fresh red organic tomatoes.'),
        ('Fresh Broccoli', 4.2, 'Green healthy broccoli florets.'),
        ('Bell Pepper', 2.8, 'Crispy colorful bell peppers.'),
    ]
    for name, price, desc in veggies:
        if not Product.objects.filter(name=name).exists():
            Product.objects.create(name=name, price=price, description=desc, category=cat_objs['Vegetables'], image=sample_img)
            print(f"Created vegetable: {name}")

    meats = [
        ('Chicken Breast', 12.0, 'Lean organic chicken breast.'),
        ('Beef Steak', 25.0, 'Premium grass-fed beef steak.'),
    ]
    for name, price, desc in meats:
        if not Product.objects.filter(name=name).exists():
            Product.objects.create(name=name, price=price, description=desc, category=cat_objs['Meat'], image=sample_img)
            print(f"Created meat: {name}")

    breads = [
        ('Whole Wheat Bread', 2.5, 'Freshly baked whole wheat bread.'),
        ('French Baguette', 1.8, 'Classic crispy French baguette.'),
    ]
    for name, price, desc in breads:
        if not Product.objects.filter(name=name).exists():
            Product.objects.create(name=name, price=price, description=desc, category=cat_objs['Bread'], image=sample_img)
            print(f"Created bread: {name}")

if __name__ == '__main__':
    setup()

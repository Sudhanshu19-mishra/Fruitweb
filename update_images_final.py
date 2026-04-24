import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'newproject.settings')
django.setup()

from newapp.models import Product

def update_images():
    mappings = {
        'Chicken Breast': 'products/chicken_breast.png',
        'Beef Steak': 'products/beef_steak.png',
        'French Baguette': 'products/french_baguette.png',
        'Whole Wheat Bread': 'products/whole_wheat_bread.png',
        'Organic Tomato': 'products/organic_tomato.png',
        'Fresh Broccoli': 'products/vegetable-item-4.jpg',
        'Bell Pepper': 'products/vegetable-item-5.jpg',
    }
    
    for name, img_path in mappings.items():
        products = Product.objects.filter(name__icontains=name)
        for p in products:
            p.image = img_path
            p.save()
            print(f"Updated {p.name} image to {img_path}")

if __name__ == '__main__':
    update_images()

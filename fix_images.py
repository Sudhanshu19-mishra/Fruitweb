import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'newproject.settings')
django.setup()

from newapp.models import Product, category

def fix():
    # Map products to actual images found in media/products
    # Example mapping based on category or name
    img_map = {
        'Fruits': 'fruite-item-1.jpg',
        'Vegetables': 'vegetable-item-1.jpg',
        'Meat': 'featur-1.jpg',
        'Bread': 'bread-item-1.jpg' # I'll check if bread-item exists, otherwise featur-2
    }
    
    # Check what files we actually have
    media_dir = 'media/products'
    files = os.listdir(media_dir)
    print(f"Available files: {files[:5]}...")

    products = Product.objects.all()
    for p in products:
        cat_name = p.category.name if p.category else 'Fruits'
        
        # Try to find a match
        target_img = ''
        if cat_name == 'Fruits':
            target_img = 'products/fruite-item-1.jpg' if 'fruite-item-1.jpg' in files else 'products/fruite-item-2.jpg'
        elif cat_name == 'Vegetables':
            target_img = 'products/vegetable-item-1.jpg' if 'vegetable-item-1.jpg' in files else 'products/vegetable-item-2.jpg'
        elif cat_name == 'Meat':
            target_img = 'products/featur-1.jpg'
        elif cat_name == 'Bread':
            target_img = 'products/featur-2.jpg'
            
        if not target_img and files:
            target_img = f"products/{files[0]}"
            
        if target_img:
            p.image = target_img
            p.save()
            print(f"Updated {p.name} image to {target_img}")

if __name__ == '__main__':
    fix()

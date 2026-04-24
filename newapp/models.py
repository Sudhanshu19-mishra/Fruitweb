# Create your models here.
from django.db import models
from django.utils import timezone


class Product(models.Model):
    name = models.CharField(max_length=100)
    price = models.FloatField()
    description = models.TextField()
    image = models.ImageField(upload_to='products/')
    category = models.ForeignKey('category', on_delete=models.CASCADE, related_name='products', null=True, blank=True)
    available = models.BooleanField(default=True)


    def __str__(self):
        return self.name

# class CartItem(models.Model):
#     product = models.ForeignKey(Product, on_delete=models.CASCADE)
#     quantity = models.PositiveIntegerField(default=1)

#     def __str__(self):
#         return f"{self.product.name} - {self.quantity}"

class user(models.Model):
    name= models.CharField(max_length=50)
    email= models.EmailField(max_length=50)
    password= models.CharField(max_length=50)
    phone_number=models.IntegerField(blank=True,null=True)
    image=models.ImageField(upload_to='image', blank=True,null=True)
    otp=models.IntegerField(blank=True,null=True)


class category(models.Model):
    name=models.CharField(max_length=50)

    def __str__(self):
        return self.name

class Cart(models.Model):
    user=models.ForeignKey(user, on_delete=models.CASCADE,related_name='Cart')
    Product=models.ForeignKey(Product, on_delete=models.CASCADE,related_name='Cart')
    quantity=models.PositiveBigIntegerField(default=1)
    total_price=models.DecimalField(max_digits=10, decimal_places=2,blank=True,null=True)
    added_at=models.DateTimeField(auto_now_add=True)
    order_status=models.BooleanField(default=False)


    def __str__(self):
       return f"{self.user.name} - {self.Product.name} (x{self.quantity})"

# wishlist
class wishlist(models.Model):
    user=models.ForeignKey(user,on_delete=models.CASCADE, related_name='wishlist')
    product=models.ForeignKey(Product,on_delete=models.CASCADE)

    def _str_(self):
        return f"{self.user.name} - {self.product.name}"


class user_review(models.Model):
    name=models.CharField(max_length=50)
    email=models.EmailField()
    review=models.CharField(max_length=500)
    Product=models.ForeignKey(Product, on_delete=models.CASCADE,)
    rating=models.IntegerField(blank=True,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def _str_(self):
        return self.subject


# class Contact(models.Model):
#     name=models.CharField(max_length=200)
#     email=models.EmailField(unique=True)
#     message=models.CharField(max_length=500)

#     def __str__(self):
        # return self.name

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
        ('cod', 'Cash on Delivery'),
    ]
    user = models.ForeignKey(user, on_delete=models.CASCADE, related_name='orders')
    razorpay_order_id = models.CharField(max_length=200, blank=True, null=True)
    razorpay_payment_id = models.CharField(max_length=200, blank=True, null=True)
    razorpay_signature = models.CharField(max_length=500, blank=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default='INR')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    first_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.CharField(max_length=300, blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Order #{self.id} - {self.user.name} - {self.status}"


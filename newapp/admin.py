from django.contrib import admin
from .models import * 
# from .models import user
# from .models import CartItem
admin.site.register(Product)  
admin.site.register(user) 
admin.site.register(wishlist)
admin.site.register(Cart)
admin.site.register(user_review)




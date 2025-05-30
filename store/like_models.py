from django.db import models
from django.contrib.auth.models import User
from .models import Product

class ProductLike(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='likes')
    created = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'product')
        ordering = ['-created']
    
    def __str__(self):
        return f"{self.user.username} likes {self.product.name}"
from django import template
from ..models import ProductLike

register = template.Library()

@register.filter
def is_liked_by(product, user):
    """Template filter to check if a product is liked by a user"""
    if not user or not user.is_authenticated:
        return False
    return ProductLike.objects.filter(user=user, product=product).exists()

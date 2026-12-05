from django.db import models
from  django.conf import settings
from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _
from apps.core.models import TimeStampedModel
class Cart(TimeStampedModel):
    customer = models.OneToOneField(
            settings.AUTH_USER_MODEL , on_delete=models.CASCADE , related_name='cart'
    )
    def __str__(self):
        return f'cart of {self.customer}'
class CartItem(TimeStampedModel):
    cart = models.ForeignKey(
        Cart , on_delete=models.CASCADE , related_name='items'
    )    
    product = models.ForeignKey(
        "catalog.Product" ,     on_delete=models.CASCADE , related_name='cart_items'
    )
    quantity = models.PositiveIntegerField(default=1)
    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity__gte=1) , 
                name="cart_item_quantity_at_least_one",
            ),
            models.UniqueConstraint(
                fields=['cart' , 'product'],
                 name="one_line_per_product_per_cart",
            )
        ]
    def __str__(self):
        return f"{self.quantity} x {self.product}"
    def clean(self):
        super().clean()
        maximum = settings.SOUQ["MAX_QUANTITY_PER_ITEM"]
        if self.quantity is not None and self.quantity < 1:
            raise ValidationError({"quantity": _("Quantity must be at least 1.")})
        
        if self.quantity is not None and self.quantity > maximum:
            raise ValidationError(
                {
                    "quantity": _("Quantity must be at most {maximum}.").format(
                        maximum=maximum
                    )
                }
            )
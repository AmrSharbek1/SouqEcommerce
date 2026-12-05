from django.db import models
from django.conf import settings
from django.core.validators import  MaxValueValidator , MinValueValidator
from apps.core.models import TimeStampedModel
class Review(TimeStampedModel):
    customer= models.ForeignKey(
        settings.AUTH_USER_MODEL , on_delete= models.CASCADE , related_name='reviews'
    )
    product = models.ForeignKey(
        'catalog.Product' , on_delete=models.CASCADE , related_name='reviews'
    )
    rating= models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1) , MaxValueValidator(5)]
    )
    comment = models.TextField(max_length=200 , blank=True)
    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(rating__gte=1) & models.Q(rating__lte = 5),
                name="review_rating_between_1_and_5",
            ),
            models.UniqueConstraint(
                fields=['customer' , 'product'], 
                name="one_review_per_customer_per_product",
            )
        ]
    def __str__(self):
        return f"Review by {self.customer} for {self.product}"





from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext as _
from apps.core.models import TimeStampedModel

class Category(TimeStampedModel):
    name  = models.CharField(max_length=100 , unique=True)
    slug =  models.SlugField(max_length=200 ,  unique=True)
    is_active = models.BooleanField(default=True)
    class Meta:
        verbose_name_plural = "categories"
    def __str__(self):
        return self.name 

class Brand(TimeStampedModel):
    name = models.CharField(max_length=100 , unique=True)
    slug = models.SlugField(max_length=200 , unique=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name
class Product(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT =  'draft' , 'Draft' 
        PUBLISHED = 'published' , 'Published'
        ARCHIEVED = 'archieved' , 'Archieved'

    category = models.ForeignKey(
        Category , on_delete=models.PROTECT , related_name='products'
    )

    brand = models.ForeignKey(
    Brand, on_delete=models.PROTECT, related_name="prdocuts", null=True, blank=True
    )    
    name =  models.CharField(max_length=200 )
    slug = models.SlugField(max_length=200 , unique=True)
    description = models.TextField(blank=True ,null=True)
    price = models.DecimalField(max_digits=10 , decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    status = models.CharField(
        max_length=20 , choices=Status.choices , default=Status.DRAFT
    )
    published_at  = models.DateTimeField(null=True , blank=True)
    class Meta :
        constraints  = [
            models.CheckConstraint(
                condition=models.Q(price__gt = 0) , name="product_price_positive"
            )
        ]
    def __str__(self):
        return self.name
    def clean(self):
        super().clean()
        if self.price is not None and self.price<=0:
            raise ValidationError({"price": _("The price must be greater than zero.")})
    @property
    def is_published(self):
        return self.status == self.Status.PUBLISHED
class ProdcutImage(TimeStampedModel):
    product = models.ForeignKey(
        Product , on_delete=models.CASCADE , related_name='images'
    )
    image_url = models.URLField(max_length=500)
    alt_text = models.CharField(max_length=200, blank=True, null=True)
    position = models.PositiveSmallIntegerField(default=0)
    class Meta:
        ordering = ["position", "id"]
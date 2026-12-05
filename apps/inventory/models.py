from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from apps.core.models import TimeStampedModel
class StockMovement(TimeStampedModel):
    class Reason(models.TextChoices):
        SALE = 'sale' , 'Sale'
        CANCELATION = 'cancellation' , 'Cancellation'
        RESTOCK = 'restock' ,'Restock'
        ADJUSTMENT = 'adjustment','Adjustment'
    product = models.ForeignKey(
    'catalog.Product' , on_delete=models.PROTECT , related_name='stock_movements'
    )
    change = models.IntegerField()
    stock_after = models.PositiveIntegerField()
    reason = models.CharField(max_length=20 , choices=Reason.choices)
    note = models.CharField(max_length=100 , blank=True , null=True)
    created_by= models.ForeignKey(
        settings.AUTH_USER_MODEL , 
        on_delete=models.PROTECT, 
        related_name='stock_movements'
    )
    order = models.ForeignKey(
        'orders.Order',  
        on_delete=models.PROTECT, 
        related_name='stock_movements', 
        null=True, 
        blank=True
    )
    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(change= 0),
                name='stock_movement_change_not_zero'
            )
        ]
    def clean(self):
        super().clean()
        if self.change == 0 :
            raise ValidationError({"change": "Change cannot be zero."})

        
        if self.reason == self.Reason.RESTOCK and self.change < 0 :
            raise ValidationError({"change": "Change must be positive for restock reason."})

        
        if self.reason == self.Reason.SALE and self.change > 0:
            raise ValidationError(
            {"change": "Change must be negative for sale reason."}
            )
        if self.reason == self.Reason.ADJUSTMENT and not self.note.strip():
            raise ValidationError({"note": "Note is required for adjustment reason."})
        
from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _
from apps.core.models import TimeStampedModel


class Order(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING_PAYMENT = "pending_payment", "Pending payment"
        PAID = "paid", "Paid"
        SHIPPED = "shipped", "Shipped"
        DELIVERED = "delivered", "Delivered"
        CANCELED = "canceled", "Canceled"

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders"
    )
    number = models.CharField(max_length=20, unique=True, editable=False)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING_PAYMENT
    )
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    shipping_fee = models.DecimalField(max_digits=10, decimal_places=2)
    shipping_recipient_name = models.CharField(max_length=100)
    shipping_phone = models.CharField(max_length=20)
    shipping_city = models.CharField(max_length=40)
    shipping_street = models.CharField(max_length=200)

    cancel_reason = models.CharField(max_length=200, blank=True, null=True)
    payment_due_at = models.DateTimeField(blank=True, null=True)
    paid_at = models.DateTimeField(blank=True, null=True)
    shipped_at = models.DateTimeField(blank=True, null=True)
    delivered_at = models.DateTimeField(blank=True, null=True)
    cancelled_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(subtotal__gte=0), name="order_subtotal_non_negative"
            ),
            models.CheckConstraint(
                condition=models.Q(shipping_fee__gte=0),
                name="order_shipping_fee_non_negative",
            ),
        ]

    def clean(self):
        super().clean()
        if self.cancel_reason and self.status != self.Status.CANCELED:
            raise ValidationError(
                {
                    "cancel_reason": _(
                        "Cancel reason can only be set if the order is canceled."
                    )
                }
            )
        if self.subtotal is not None and self.subtotal < 0:
            raise ValidationError({"subtotal": _("Subtotal must be non-negative.")})
        if self.shipping_fee is not None and self.shipping_fee < 0:
            raise ValidationError(
                {"shipping_fee": _("Shipping fee must be non-negative.")}
            )

    @property
    def total(self):
        return self.subtotal + self.shipping_fee


class OrderItem(TimeStampedModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(
        "catalog.Product", on_delete=models.PROTECT, related_name="order_items"
    )
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity__gte=1),
                name="order_item_quantity_at_least_one",
            ),
            models.CheckConstraint(
                condition=models.Q(unit_price__gt=0),
                name="order_item_unit_price_positive",
            ),
            models.UniqueConstraint(
                fields=["order", "product"],
                name="one_line_per_product_per_order",
            ),
        ]

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

    @property
    def total_price(self):
        return self.quantity * self.unit_price
    
class OrderStatusHistory(TimeStampedModel):
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="status_history"
    )
    from_status = models.CharField(
        max_length=20, choices=Order.Status.choices, blank=True, null=True
    )
    to_status = models.CharField(max_length=20, choices=Order.Status.choices)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="order_status_changes",
    )
    note = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        verbose_name_plural = "Order Status Histories"

    def clean(self):
        super().clean()
        if self.from_status == self.to_status:
            raise ValidationError(
                {
                    "to_status": _(
                        "The new status must be different from the old status."
                    )
                }
            )
        if self.from_status is None and self.to_status != Order.Status.PENDING_PAYMENT:
            raise ValidationError(
                {
                    "to_status": _(
                        "The first status of an order must be 'Pending Payment'."
                    )
                }
            )
    def __str__(self):
        return f"Order {self.order.number} - {self.to_status}"



class Payment(TimeStampedModel):
    class Status(models.TextChoices):
        SUCCEEDED = "succeeded", "Succeeded"
        FAILED = "failed", "Failed"
        REFUNDED = "refunded", "Refunded"

    order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name="payments")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices)
    provider_reference = models.CharField(max_length=100, unique=True)
    failure_reason = models.CharField(max_length=50, blank=True)
    refunded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["order"],
                condition=models.Q(status__in=["succeeded", "refunded"]),
                name="one_successful_payment_per_order",
            )
        ]

    def __str__(self):
        return f"{self.provider_reference}  {self.status}"
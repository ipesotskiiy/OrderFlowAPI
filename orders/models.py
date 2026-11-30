from django.conf import settings
from django.db import models
from django.db.models import CheckConstraint, Q, UniqueConstraint

from catalog.models import Product
from warehouses.models import Warehouse


# Create your models here.
class Order(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft"
        RESERVED = "reserved"
        CONFIRMED = "confirmed"
        CANCELLED = "cancelled"
        EXPIRED = "expired"

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="customer_orders",
    )
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.PROTECT,
        related_name="warehouse_orders",
    )
    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    datetime_confirm_advance = models.DateTimeField(
        verbose_name="Datetime to confirm advance",
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(verbose_name="Order created", auto_now_add=True)
    updated_at = models.DateTimeField(verbose_name="Order updated", auto_now=True)

    class Meta:
        verbose_name = "Order"
        verbose_name_plural = "Orders"

    def __str__(self) -> str:
        return f"{self.customer.email} | {self.warehouse.name} | {self.status}"


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="order_items",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="product_order_items",
    )
    quantity = models.PositiveIntegerField(verbose_name="Quantity product in order")
    unit_price = models.DecimalField(
        verbose_name="Unit price in order",
        max_digits=12,
        decimal_places=2,
    )
    created_at = models.DateTimeField(
        verbose_name="Order item created",
        auto_now_add=True,
    )
    updated_at = models.DateTimeField(
        verbose_name="Order item updated",
        auto_now=True,
    )

    class Meta:
        verbose_name = "Order item"
        verbose_name_plural = "Order items"

        constraints = [
            CheckConstraint(
                condition=Q(quantity__gt=0),
                name="quantity_gt_0",
                violation_error_message="Quantity must be greater than 0",
            ),
            UniqueConstraint(
                fields=["order", "product"],
                name="unique_order_item_order_and_product",
                violation_error_message=(
                    "This product is already assigned to this order."
                )
            )
        ]

    def __str__(self) -> str:
        return f"{self.product.name}-{self.quantity}-{self.unit_price}"


class Violation(models.Model):
    class Reason(models.TextChoices):
        NO_SHOW = "no_show", "no show for order"
        REMAINING_PAYMENT_NOT_PAID = (
            "remaining_payment_not_paid",
            "non-payment of the remaining portion",
        )
        REFUSED_TO_RECEIVE = (
            "refused_to_receive",
            "refusal to accept delivery after the permitted "
            "cancellation period"
        )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="violations",
    )
    order = models.OneToOneField(
        Order,
        on_delete=models.PROTECT,
        related_name="violation",
    )

    reason = models.CharField(
        verbose_name="Reason for the violation",
        choices=Reason.choices,
        max_length=70,
    )
    occurred_at = models.DateTimeField(verbose_name="Actual time of the violation")
    created_at = models.DateTimeField(
        verbose_name="Registration time",
        auto_now_add=True,
    )

    class Meta:
        verbose_name = "Violation"
        verbose_name_plural = "Violations"

        indexes = [
            models.Index(fields=["user", "occurred_at"]),
        ]

    def __str__(self) -> str:
        return (
            f"Order:{self.order} "
            f"| User:{self.user} "
            f"| Reason: {self.get_reason_display()}"
        )



from django.conf import settings
from django.db import models

from catalogue.models import Product, Store


class Batch(models.Model):
    """One product delivered to one store with one expiry date."""

    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    store = models.ForeignKey(Store, on_delete=models.PROTECT)
    expiry_date = models.DateField()
    received_quantity = models.DecimalField(max_digits=10, decimal_places=3)
    remaining_quantity = models.DecimalField(max_digits=10, decimal_places=3)
    confirmed_on = models.DateField(help_text="Day of the last quantity count.")
    is_discounted = models.BooleanField(default=False)

    class Meta:
        indexes = [models.Index(fields=["store", "expiry_date"])]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(remaining_quantity__gte=0), name="remaining_not_negative"
            )
        ]

    def __str__(self):
        return f"{self.product}, {self.expiry_date}"


class BatchEvent(models.Model):
    """Every change of a batch: what was done, by whom and when (FR-11, FR-14)."""

    class Kind(models.TextChoices):
        CREATED = "created", "Принято"
        COUNTED = "counted", "Пересчитано"
        SOLD = "sold", "Продано"
        EXCHANGED = "exchanged", "Обменяно"
        DISCOUNTED = "discounted", "Скидка"

    batch = models.ForeignKey(Batch, on_delete=models.CASCADE, related_name="events")
    kind = models.CharField(max_length=10, choices=Kind)
    old_quantity = models.DecimalField(max_digits=10, decimal_places=3)
    new_quantity = models.DecimalField(max_digits=10, decimal_places=3)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "pk"]

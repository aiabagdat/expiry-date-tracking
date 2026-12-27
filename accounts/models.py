from django.conf import settings
from django.db import models

from catalogue.models import Store


class Profile(models.Model):
    """The role of a user. A seller works in one store, an owner sees all stores."""

    class Role(models.TextChoices):
        OWNER = "owner", "Владелец"
        SELLER = "seller", "Продавец"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=Role)
    store = models.ForeignKey(Store, null=True, blank=True, on_delete=models.PROTECT)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(role="owner") | models.Q(store__isnull=False),
                name="seller_has_store",
            )
        ]

    def __str__(self):
        return f"{self.user} ({self.get_role_display()})"

from django.contrib import admin

from .models import Batch, BatchEvent


class ReadOnlyAdmin(admin.ModelAdmin):
    """Batches change only through batches.services, so that every change is logged."""

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Batch)
class BatchAdmin(ReadOnlyAdmin):
    list_display = ["product", "store", "expiry_date", "remaining_quantity"]
    list_filter = ["store"]


@admin.register(BatchEvent)
class BatchEventAdmin(ReadOnlyAdmin):
    list_display = ["batch", "kind", "old_quantity", "new_quantity", "user", "created_at"]

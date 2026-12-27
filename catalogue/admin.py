from django.contrib import admin

from .models import DailySales, Product, ProductGroup, Store, Supplier


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "barcode", "supplier", "group", "is_perishable"]
    list_filter = ["is_perishable", "group"]
    search_fields = ["name", "barcode"]


admin.site.register([Store, Supplier, ProductGroup, DailySales])

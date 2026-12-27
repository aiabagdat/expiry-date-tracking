from django.db import models


class Store(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Supplier(models.Model):
    name = models.CharField(max_length=200, unique=True)

    def __str__(self):
        return self.name


class ProductGroup(models.Model):
    """Products with a similar shelf life, for example yoghurt or cooked sausage."""

    name = models.CharField(max_length=100, unique=True)
    warning_days = models.PositiveSmallIntegerField(default=3)

    def __str__(self):
        return self.name


class Product(models.Model):
    # Suppliers of ready meals print one barcode on several dishes, so it is not unique.
    barcode = models.CharField(max_length=14, db_index=True)
    name = models.CharField(max_length=300)
    supplier = models.ForeignKey(Supplier, null=True, blank=True, on_delete=models.SET_NULL)
    group = models.ForeignKey(ProductGroup, null=True, blank=True, on_delete=models.SET_NULL)
    is_perishable = models.BooleanField(default=False)

    DEFAULT_WARNING_DAYS = 3

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["barcode", "name"], name="one_product_per_code_and_name")
        ]

    def __str__(self):
        return self.name

    @property
    def warning_days(self):
        return self.group.warning_days if self.group else self.DEFAULT_WARNING_DAYS


class DailySales(models.Model):
    """Units of one product sold in one store on one day, imported from UMAG."""

    store = models.ForeignKey(Store, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    date = models.DateField()
    quantity = models.DecimalField(max_digits=10, decimal_places=3)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["store", "product", "date"], name="one_sales_row_per_day"
            )
        ]

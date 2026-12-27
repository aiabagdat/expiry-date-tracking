from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from accounts.models import Profile
from batches.models import Batch
from batches.services import register_batch
from catalogue.models import DailySales, Product, ProductGroup, Store, Supplier

PASSWORD = "demo-pass-2027"

# Invented products with in-store barcodes: name, code, group, supplier, units sold per day.
PRODUCTS = [
    ("Йогурт клубничный 200 г", "2000000000015", "Йогурт", "Поставщик А", 2),
    ("Кефир 1 л", "2000000000022", "Кефир", "Поставщик А", 4),
    ("Сметана 400 г", "2000000000039", "Сметана", "Поставщик Б", 1),
    ("Сэндвич с курицей", "2000000000046", "Готовая еда", None, None),
    # Two dishes with one barcode, as some suppliers print them.
    ("Салат Оливье", "2000000000053", "Готовая еда", "Поставщик В", None),
    ("Салат Цезарь", "2000000000053", "Готовая еда", "Поставщик В", None),
]
WARNING_DAYS = {"Йогурт": 3, "Кефир": 3, "Сметана": 2, "Готовая еда": 0}


class Command(BaseCommand):
    help = "Fill an empty development database with invented data."

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Demo data has a public password and needs DEBUG=1.")
        if Store.objects.exists():
            raise CommandError("The database is not empty.")
        today = timezone.localdate()
        stores = [Store.objects.create(name=f"Магазин {n}") for n in (1, 2, 3)]
        users = get_user_model().objects
        owner = users.create_superuser("owner", password=PASSWORD)
        Profile.objects.create(user=owner, role=Profile.Role.OWNER)
        for number, store in enumerate(stores, 1):
            seller = users.create_user(f"seller{number}", password=PASSWORD)
            Profile.objects.create(user=seller, role=Profile.Role.SELLER, store=store)

        products = []
        for name, barcode, group, supplier, sold in PRODUCTS:
            product = Product.objects.create(
                name=name,
                barcode=barcode,
                is_perishable=True,
                group=ProductGroup.objects.get_or_create(
                    name=group, defaults={"warning_days": WARNING_DAYS[group]}
                )[0],
                supplier=supplier and Supplier.objects.get_or_create(name=supplier)[0],
            )
            products.append(product)
            if sold:
                DailySales.objects.bulk_create(
                    DailySales(store=stores[0], product=product, quantity=sold,
                               date=today - timedelta(days=day))
                    for day in range(1, 29)
                )

        yoghurt, kefir, cream, sandwich, *_ = products
        for product, days, quantity in [
            (yoghurt, 10, 50), (kefir, 2, 6), (sandwich, 0, 5), (yoghurt, 9, 5),
        ]:
            register_batch(product, stores[0], today + timedelta(days=days), quantity, owner, today)
        expired = register_batch(cream, stores[0], today, 3, owner, today)
        Batch.objects.filter(pk=expired.pk).update(expiry_date=today - timedelta(days=1))
        self.stdout.write(f"Users: owner, seller1, seller2, seller3. Password: {PASSWORD}")

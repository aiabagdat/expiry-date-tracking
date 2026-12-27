"""Early check of NFR-01: response time of the daily list with 5,000 batches.

Run on an empty development database after migrate and seed_demo:
    python manage.py shell < scripts/measure_daily_list.py
"""
import random
import statistics
import time
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import Client
from django.utils import timezone

from batches.models import Batch
from catalogue.models import DailySales, Product, ProductGroup, Store

random.seed(1)
today = timezone.localdate()
store = Store.objects.order_by("pk").first()
group = ProductGroup.objects.order_by("pk").first()
Product.objects.bulk_create(
    Product(barcode=f"29{number:011d}", name=f"Product {number}", group=group)
    for number in range(2000)
)
products = list(Product.objects.filter(name__startswith="Product "))
DailySales.objects.bulk_create(
    (DailySales(store=store, product=product, quantity=2, date=today - timedelta(days=day))
     for product in products for day in range(1, 29)),
    batch_size=5000,
)
Batch.objects.bulk_create(
    Batch(product=random.choice(products), store=store, received_quantity=9,
          remaining_quantity=9, confirmed_on=today,
          expiry_date=today + timedelta(days=random.randint(0, 30)))
    for _ in range(5000)
)

client = Client(headers={"host": "localhost"})
client.force_login(get_user_model().objects.get(username="seller1"))
times = []
for _ in range(20):
    start = time.perf_counter()
    response = client.get("/")
    times.append(time.perf_counter() - start)
    assert response.status_code == 200
times.sort()
print(f"Database: {connection.vendor}, batches: {Batch.objects.count()}")
print(f"Median {statistics.median(times):.2f} s, 95th percentile {times[18]:.2f} s")

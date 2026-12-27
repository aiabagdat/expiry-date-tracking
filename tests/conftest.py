from datetime import date, timedelta

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone

from accounts.models import Profile
from batches.services import register_batch
from catalogue.models import DailySales, Product, Store

TODAY = date(2027, 1, 10)


@pytest.fixture
def today(monkeypatch):
    monkeypatch.setattr(timezone, "localdate", lambda *args: TODAY)
    return TODAY


@pytest.fixture
def stores(db):
    return [Store.objects.create(name=f"Store {n}") for n in (1, 2, 3)]


@pytest.fixture
def seller(stores):
    user = get_user_model().objects.create_user("seller", password="x")
    Profile.objects.create(user=user, role=Profile.Role.SELLER, store=stores[0])
    return user


@pytest.fixture
def owner(stores):
    user = get_user_model().objects.create_user("owner", password="x")
    Profile.objects.create(user=user, role=Profile.Role.OWNER)
    return user


@pytest.fixture
def make_product(db):
    def make(number=1, **fields):
        fields.setdefault("barcode", f"20000000000{number:02d}")
        return Product.objects.create(name=f"Product {number}", **fields)

    return make


@pytest.fixture
def make_batch(stores, seller):
    """Registers a batch on 10 January. Expired batches are registered on an earlier day."""

    def make(product, expiry_date, quantity, store=None):
        received = min(TODAY, expiry_date)
        return register_batch(product, store or stores[0], expiry_date, quantity, seller, received)

    return make


@pytest.fixture
def sell(stores):
    def add(product, per_day, days=28):
        DailySales.objects.bulk_create(
            DailySales(store=stores[0], product=product, quantity=per_day,
                       date=TODAY - timedelta(days=day))
            for day in range(1, days + 1)
        )

    return add
